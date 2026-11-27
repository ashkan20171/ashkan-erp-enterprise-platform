from __future__ import annotations
import hashlib, os, shutil, sqlite3, subprocess, tempfile, time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from sqlalchemy.orm import Session
from backend.app.models.dr_validation import DRValidationPolicy, DRValidationExecution
from backend.app.services.backup import BackupService
from backend.app.core.config import settings

class DRValidationService:
    @staticmethod
    def _inventory():
        return BackupService().list_backups()

    @staticmethod
    def overview(db: Session):
        policies=db.query(DRValidationPolicy).count(); rows=db.query(DRValidationExecution).order_by(DRValidationExecution.id.desc()).limit(500).all()
        completed=[x for x in rows if x.status=='passed']
        return {'policies':policies,'executions':len(rows),'passed':len(completed),'failed':sum(x.status=='failed' for x in rows),'latest':DRValidationService.serialize(rows[0]) if rows else None,'average_rto_seconds':round(sum(x.rto_seconds for x in completed)/len(completed),2) if completed else 0,'average_rpo_seconds':round(sum(x.rpo_seconds for x in completed)/len(completed),2) if completed else 0,'mode':'isolated_staging_validation'}

    @staticmethod
    def serialize(row):
        return {c.name:getattr(row,c.name) for c in row.__table__.columns}

    @staticmethod
    def create_policy(db: Session, data):
        interval=max(1,min(720,int(data.get('interval_hours',24))))
        age=max(1,min(8760,int(data.get('max_backup_age_hours',24))))
        row=DRValidationPolicy(name=str(data.get('name') or 'Continuous DR Validation')[:140],interval_hours=interval,max_backup_age_hours=age,enabled=bool(data.get('enabled',True)),require_approval=bool(data.get('require_approval',False)),next_run_at=datetime.utcnow() if data.get('enabled',True) else None)
        db.add(row);db.commit();db.refresh(row);return row

    @staticmethod
    def _sqlite_counts(path: Path):
        uri=f'file:{path.as_posix()}?mode=ro'
        with sqlite3.connect(uri,uri=True,timeout=10) as conn:
            conn.execute('PRAGMA query_only=ON')
            integrity=conn.execute('PRAGMA integrity_check').fetchone()[0]
            tables=[r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name").fetchall()]
            if integrity!='ok': raise ValueError(f'SQLite integrity check failed: {integrity}')
            counts={}
            for table in tables:
                safe=table.replace('"','""')
                counts[table]=int(conn.execute(f'SELECT COUNT(*) FROM "{safe}"').fetchone()[0])
            return integrity,counts

    @staticmethod
    def validate(db: Session, backup_file: str, actor: str, policy_id: int | None=None, max_age_hours: int=8760):
        started=time.monotonic(); started_at=datetime.utcnow(); record=None
        try:
            backup=next((x for x in DRValidationService._inventory() if x.get('file')==backup_file),None)
            if not backup: raise ValueError('Backup does not exist in the configured backup inventory')
            source=Path(backup.get('path','')).resolve()
            if not source.is_file(): raise ValueError('Backup file is missing')
            digest=hashlib.sha256()
            with source.open('rb') as stream:
                for chunk in iter(lambda:stream.read(1024*1024),b''): digest.update(chunk)
            actual=digest.hexdigest()
            if actual != backup.get('sha256'): raise ValueError('Backup checksum mismatch; validation blocked')
            age=max(0,(datetime.now(timezone.utc)-datetime.fromtimestamp(source.stat().st_mtime,tz=timezone.utc)).total_seconds())
            rpo=age
            suffix=source.suffix.lower(); details={}; source_tables=restored_tables=source_rows=restored_rows=0
            if suffix in ('.sqlite3','.sqlite','.db'):
                root_value=os.getenv('DR_STAGING_ROOT','').strip()
                if not root_value: raise ValueError('Set DR_STAGING_ROOT to an isolated staging directory before SQLite validation')
                root=Path(root_value).expanduser().resolve(); root.mkdir(parents=True,exist_ok=True)
                backup_dir=Path(settings.backup_dir).resolve()
                if root==backup_dir or root in backup_dir.parents or backup_dir in root.parents: raise ValueError('Staging and backup directories must be separate')
                with tempfile.TemporaryDirectory(prefix='ashkan-dr-validation-',dir=str(root)) as temp:
                    target=Path(temp)/'validated-restore.sqlite3'
                    shutil.copyfile(source,target)
                    source_integrity,source_counts=DRValidationService._sqlite_counts(source)
                    restored_integrity,restored_counts=DRValidationService._sqlite_counts(target)
                    source_tables=len(source_counts);restored_tables=len(restored_counts)
                    source_rows=sum(source_counts.values());restored_rows=sum(restored_counts.values())
                    identical=source_counts==restored_counts and source_integrity==restored_integrity
                    if not identical: raise ValueError('Restored staging database differs from the source backup')
                    details={'adapter':'sqlite_isolated_restore_validation','integrity_check':restored_integrity,'table_counts_match':True,'row_counts_match':True,'table_row_counts':restored_counts,'staging_artifact_removed':True,'production_mutated':False}
            elif suffix=='.dump':
                binary=shutil.which('pg_restore')
                if not binary: raise ValueError('pg_restore is required to inspect PostgreSQL custom-format backups')
                proc=subprocess.run([binary,'--list',str(source)],capture_output=True,text=True,timeout=60,check=False)
                if proc.returncode: raise ValueError(('pg_restore archive inspection failed: '+(proc.stderr or proc.stdout))[-1000:])
                entries=[line for line in proc.stdout.splitlines() if line.strip() and not line.startswith(';')]
                if not entries: raise ValueError('PostgreSQL archive contains no restore entries')
                details={'adapter':'postgres_archive_validation','archive_entries':len(entries),'full_restore_performed':False,'production_mutated':False,'note':'Archive structure inspected; a full isolated PostgreSQL restore drill is required for end-to-end validation'}
            else: raise ValueError(f'Unsupported backup format: {suffix}')
            rto=round(time.monotonic()-started,3)
            result={'checksum_verified':True,'backup_age_seconds':round(age,2),'backup_age_within_policy':age<=max_age_hours*3600,'details':details,'production_mutated':False,'staging_only':True,'recommendations':[]}
            if age>max_age_hours*3600: result['recommendations'].append('Increase backup frequency; backup age exceeds policy.')
            if suffix=='.dump': result['recommendations'].append('Run a full PostgreSQL restore drill in a dedicated empty staging database.')
            status='passed' if result['backup_age_within_policy'] else 'warning'
            record=DRValidationExecution(policy_id=policy_id,backup_file=backup_file,backup_sha256=actual,status=status,format='sqlite' if suffix in ('.sqlite3','.sqlite','.db') else 'postgres_dump',rto_seconds=rto,rpo_seconds=round(rpo,2),source_table_count=source_tables,restored_table_count=restored_tables,source_row_count=source_rows,restored_row_count=restored_rows,result=result,executed_by=str(actor)[:120],started_at=started_at,completed_at=datetime.utcnow())
        except Exception as exc:
            record=DRValidationExecution(policy_id=policy_id,backup_file=backup_file or 'unknown',backup_sha256='',status='failed',format=Path(backup_file or '').suffix.lstrip('.')[:24],rto_seconds=round(time.monotonic()-started,3),result={'error':str(exc)[:1200],'production_mutated':False},executed_by=str(actor)[:120],started_at=started_at,completed_at=datetime.utcnow())
        db.add(record)
        if policy_id:
            policy=db.get(DRValidationPolicy,policy_id)
            if policy:
                policy.last_run_at=datetime.utcnow();policy.next_run_at=datetime.utcnow()+timedelta(hours=policy.interval_hours)
        db.commit();db.refresh(record)
        return record

    @staticmethod
    def run_due(db: Session, actor='scheduler'):
        now=datetime.utcnow(); policies=db.query(DRValidationPolicy).filter(DRValidationPolicy.enabled.is_(True),DRValidationPolicy.next_run_at<=now).all(); results=[]
        for policy in policies:
            candidates=[]
            for item in DRValidationService._inventory():
                try:
                    path=Path(item.get('path','')); digest=hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else ''
                    if digest and digest==item.get('sha256'): candidates.append(item)
                except OSError:
                    continue
            if not candidates:
                results.append(DRValidationService.validate(db,'',actor,policy.id,policy.max_backup_age_hours));continue
            newest=max(candidates,key=lambda x:x.get('created_at',''))
            if policy.require_approval:
                pending=DRValidationExecution(policy_id=policy.id,backup_file=newest['file'],backup_sha256=newest.get('sha256',''),status='pending_approval',format='scheduled',result={'approval_required':True,'message':'Scheduled validation is awaiting administrator approval.','production_mutated':False},executed_by='scheduler',started_at=now)
                db.add(pending);policy.last_run_at=now;policy.next_run_at=now+timedelta(hours=policy.interval_hours);db.commit();db.refresh(pending);results.append(pending)
            else:
                results.append(DRValidationService.validate(db,newest['file'],actor,policy.id,policy.max_backup_age_hours))
        return [DRValidationService.serialize(x) for x in results]
