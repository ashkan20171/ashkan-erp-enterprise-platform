from __future__ import annotations
import hashlib, os, shutil, sqlite3, subprocess, time
from pathlib import Path
from sqlalchemy.engine.url import make_url
from sqlalchemy import create_engine, inspect
from backend.app.core.config import settings
from backend.app.db.session import engine as app_engine
from backend.app.models.disaster_recovery_orchestrator import DisasterRecoveryRun
from backend.app.models.dr_staging_adapter import DRStagingAdapterExecution
from backend.app.services.backup import BackupService

CONFIRMATION = 'RESTORE_TO_STAGING_ONLY'

class DRStagingAdapters:
    @staticmethod
    def capabilities():
        enabled=os.getenv('DR_STAGING_ENABLED','false').lower()=='true'
        root=os.getenv('DR_STAGING_ROOT','').strip()
        pg_url=os.getenv('DR_STAGING_DATABASE_URL','').strip()
        return {
            'enabled': enabled,
            'target_environment': 'staging',
            'adapters': [
                {'key':'sqlite_staging_restore','available':enabled and bool(root),'mode':'isolated_file_restore','description':'Restore a verified SQLite backup into a new file under DR_STAGING_ROOT.'},
                {'key':'postgres_staging_restore','available':enabled and bool(pg_url) and bool(shutil.which('pg_restore')),'mode':'isolated_database_restore','description':'Restore into a dedicated, empty PostgreSQL database whose name starts with ashkan_dr_staging_.'},
                {'key':'redis_health_probe','available':bool(os.getenv('DR_STAGING_REDIS_URL')),'mode':'read_only_probe','description':'PING-only Redis connectivity check; no keys are modified.'},
                {'key':'http_health_probe','available':bool(os.getenv('DR_STAGING_HEALTH_URLS')),'mode':'read_only_probe','description':'GET-only health checks against explicitly configured staging endpoints.'},
            ],
            'safety': {'production_restore_supported':False,'requires_explicit_approval':True,'confirmation_phrase':CONFIRMATION,'data_mutation_scope':'dedicated staging target only'}
        }

    @staticmethod
    def _verified_backup(run: DisasterRecoveryRun):
        if not run.backup_file or not run.backup_sha256:
            raise ValueError('A verified backup is required for staging restore')
        matches=[x for x in BackupService().list_backups() if x['file']==run.backup_file]
        if not matches:
            raise ValueError('The selected backup no longer exists')
        backup=matches[0]; path=Path(backup['path']).resolve()
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != run.backup_sha256 or digest != backup['sha256']:
            raise ValueError('Backup checksum verification failed')
        return path, backup

    @staticmethod
    def _sqlite_restore(run, backup_path: Path, actor: str):
        root_value=os.getenv('DR_STAGING_ROOT','').strip()
        if not root_value:
            raise ValueError('DR_STAGING_ROOT must point to a dedicated staging directory')
        root=Path(root_value).expanduser().resolve()
        backup_dir=Path(settings.backup_dir).resolve()
        if root == backup_dir or root in backup_dir.parents or backup_dir in root.parents:
            raise ValueError('Staging directory must be separate from the backup directory')
        root.mkdir(parents=True,exist_ok=True)
        target=(root/f'ashkan-dr-staging-run-{run.id}.sqlite3').resolve()
        if target.parent != root or target.exists():
            raise ValueError('Staging target already exists or is outside the configured staging root')
        partial=target.with_suffix(target.suffix+'.partial')
        if partial.exists(): raise ValueError('A previous partial staging restore exists; inspect it before retrying')
        try:
            with backup_path.open('rb') as src, partial.open('xb') as dst:
                shutil.copyfileobj(src,dst,1024*1024);dst.flush();os.fsync(dst.fileno())
            with sqlite3.connect(f'file:{partial.as_posix()}?mode=ro',uri=True) as conn:
                integrity=conn.execute('PRAGMA integrity_check').fetchone()[0]
                tables=conn.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table'").fetchone()[0]
            if integrity!='ok': raise ValueError(f'SQLite integrity check failed: {integrity}')
            if tables < 1: raise ValueError('SQLite backup contains no tables; refusing to publish an empty staging restore')
            os.replace(partial,target)
            return {'adapter':'sqlite_staging_restore','status':'completed','target_reference':str(target),'integrity_check':integrity,'table_count':tables,'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'data_mutated':True,'scope':'isolated_staging_file','approved_by':actor}
        except Exception:
            if partial.exists(): partial.unlink()
            if target.exists(): target.unlink()
            raise

    @staticmethod
    def _postgres_restore(run, backup_path: Path, actor: str):
        raw=os.getenv('DR_STAGING_DATABASE_URL','').strip()
        if not raw: raise ValueError('DR_STAGING_DATABASE_URL is not configured')
        if not shutil.which('pg_restore'): raise ValueError('pg_restore is not installed')
        target_url=make_url(raw)
        db_name=target_url.database or ''
        if not db_name.startswith('ashkan_dr_staging_'):
            raise ValueError('PostgreSQL target database must start with ashkan_dr_staging_')
        app_url=app_engine.url
        if (target_url.host or 'localhost')==(app_url.host or 'localhost') and db_name==app_url.database:
            raise ValueError('Refusing to restore into the application database')
        target_engine=create_engine(raw,pool_pre_ping=True)
        try:
            existing=inspect(target_engine).get_table_names(schema='public')
            if existing: raise ValueError('PostgreSQL staging target must be empty; existing tables were found')
            env=os.environ.copy()
            if target_url.password: env['PGPASSWORD']=target_url.password
            command=['pg_restore','--no-owner','--no-privileges','--exit-on-error','--single-transaction','-h',target_url.host or 'localhost','-p',str(target_url.port or 5432),'-U',target_url.username or 'postgres','-d',db_name,str(backup_path)]
            started=time.monotonic()
            completed=subprocess.run(command,env=env,capture_output=True,text=True,timeout=1800,check=False)
            if completed.returncode:
                raise RuntimeError((completed.stderr or completed.stdout or 'pg_restore failed')[-1800:])
            tables=inspect(target_engine).get_table_names(schema='public')
            if not tables: raise RuntimeError('Restore finished but no public tables were detected')
            return {'adapter':'postgres_staging_restore','status':'completed','target_reference':f'{target_url.host or "localhost"}/{db_name}','table_count':len(tables),'tables':tables[:80],'duration_seconds':round(time.monotonic()-started,2),'data_mutated':True,'scope':'dedicated_empty_staging_database','approved_by':actor}
        finally:
            target_engine.dispose()

    @staticmethod
    def _read_only_probes():
        results=[]
        redis_url=os.getenv('DR_STAGING_REDIS_URL','').strip()
        if redis_url:
            try:
                import redis
                client=redis.Redis.from_url(redis_url,socket_connect_timeout=3,socket_timeout=3)
                results.append({'adapter':'redis_health_probe','status':'healthy' if client.ping() else 'failed','operation':'PING','mutated':False})
            except Exception as exc: results.append({'adapter':'redis_health_probe','status':'failed','operation':'PING','mutated':False,'detail':str(exc)[:400]})
        urls=[x.strip() for x in os.getenv('DR_STAGING_HEALTH_URLS','').split(';') if x.strip()]
        if urls:
            import urllib.request
            from urllib.parse import urlparse
            for url in urls[:12]:
                parsed=urlparse(url);host=(parsed.hostname or '').lower()
                if parsed.scheme!='https' and host not in ('localhost','127.0.0.1','::1'):
                    results.append({'adapter':'http_health_probe','url':url,'status':'blocked','mutated':False,'detail':'Only HTTPS or loopback HTTP staging endpoints are allowed'});continue
                if not (host in ('localhost','127.0.0.1','::1') or host.endswith('.staging')):
                    results.append({'adapter':'http_health_probe','url':url,'status':'blocked','mutated':False,'detail':'Host is not an approved staging host'});continue
                try:
                    class NoRedirect(urllib.request.HTTPRedirectHandler):
                        def redirect_request(self, req, fp, code, msg, headers, newurl): return None
                    request=urllib.request.Request(url,method='GET',headers={'User-Agent':'AshkanERP-DR-HealthProbe/0.69'})
                    opener=urllib.request.build_opener(NoRedirect)
                    with opener.open(request,timeout=5) as response: status=response.status
                    results.append({'adapter':'http_health_probe','url':url,'status':'healthy' if 200<=status<300 else 'failed','http_status':status,'mutated':False})
                except Exception as exc: results.append({'adapter':'http_health_probe','url':url,'status':'failed','mutated':False,'detail':str(exc)[:400]})
        return results

    @staticmethod
    def restore_to_staging(db, run_id: int, actor: str, approved: bool, confirmation: str):
        if os.getenv('DR_STAGING_ENABLED','false').lower()!='true':
            raise ValueError('Staging adapters are disabled. Set DR_STAGING_ENABLED=true after configuring an isolated staging target.')
        if not approved or confirmation != CONFIRMATION:
            raise ValueError(f'Explicit administrator approval and confirmation phrase {CONFIRMATION} are required')
        run=db.get(DisasterRecoveryRun,run_id)
        if not run or run.status!='completed' or run.mode!='simulation':
            raise ValueError('A successfully completed simulation run is required before staging restore')
        started=time.monotonic()
        try:
            backup_path,backup=DRStagingAdapters._verified_backup(run)
            if backup_path.suffix=='.sqlite3':
                result=DRStagingAdapters._sqlite_restore(run,backup_path,actor)
            elif backup_path.suffix=='.dump':
                result=DRStagingAdapters._postgres_restore(run,backup_path,actor)
            else:
                raise ValueError('Unsupported backup format for staging restore')
            probes=DRStagingAdapters._read_only_probes()
            result['health_probes']=probes
            result['all_configured_probes_healthy']=all(x['status']=='healthy' for x in probes) if probes else None
            result['backup_file']=backup['file'];result['backup_sha256']=backup['sha256']
            row=DRStagingAdapterExecution(run_id=run.id,adapter=result['adapter'],target_environment='staging',target_reference=result['target_reference'],status='completed',approved_by=actor,duration_seconds=round(time.monotonic()-started,2),result=result)
        except Exception as exc:
            failure={'status':'failed','detail':str(exc)[:1200],'data_mutated':False,'target_environment':'staging','approved_by':actor}
            row=DRStagingAdapterExecution(run_id=run.id,adapter='staging_restore',target_environment='staging',target_reference='',status='failed',approved_by=actor,duration_seconds=round(time.monotonic()-started,2),result=failure)
            db.add(row);db.commit()
            raise
        db.add(row);db.commit();db.refresh(row)
        return row
