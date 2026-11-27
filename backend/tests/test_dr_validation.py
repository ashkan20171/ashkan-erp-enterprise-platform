import hashlib
import os
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from backend.app.core.config import settings
from backend.app.models.dr_validation import DRValidationPolicy, DRValidationExecution
from backend.app.services.dr_validation import DRValidationService
from backend.app.services.backup import BackupService

class DRValidationTests(unittest.TestCase):
    def test_sqlite_backup_is_verified_in_temporary_staging_and_counts_match(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp); backup_dir=root/'backups'; staging=root/'staging'; backup_dir.mkdir(); staging.mkdir()
            backup=backup_dir/'ashkanerp-test.sqlite3'
            with sqlite3.connect(backup) as conn:
                conn.execute('CREATE TABLE sample (id INTEGER PRIMARY KEY, value TEXT)')
                conn.executemany('INSERT INTO sample(value) VALUES (?)',[('one',),('two',)])
            digest=hashlib.sha256(backup.read_bytes()).hexdigest()
            previous=settings.backup_dir; settings.backup_dir=str(backup_dir); os.environ['DR_STAGING_ROOT']=str(staging)
            database=create_engine('sqlite:///'+str(root/'validation.db'))
            try:
                DRValidationPolicy.__table__.create(database); DRValidationExecution.__table__.create(database)
                session=sessionmaker(bind=database)()
                with patch.object(BackupService,'list_backups',return_value=[{'file':backup.name,'path':str(backup),'sha256':digest}]):
                    result=DRValidationService.validate(session,backup.name,'unit-test',None,8760)
                self.assertEqual(result.status,'passed')
                self.assertEqual(result.source_table_count,result.restored_table_count)
                self.assertEqual(result.source_row_count,result.restored_row_count)
                self.assertFalse(list(staging.iterdir()))
                self.assertFalse(result.result['production_mutated'])
                session.close()
            finally:
                database.dispose();settings.backup_dir=previous;os.environ.pop('DR_STAGING_ROOT',None)

    def test_scheduled_policy_requires_approval_when_configured(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp); backup=root/'ashkanerp-test.sqlite3'
            with sqlite3.connect(backup) as conn: conn.execute('CREATE TABLE sample (id INTEGER PRIMARY KEY)')
            digest=hashlib.sha256(backup.read_bytes()).hexdigest()
            database=create_engine('sqlite:///'+str(root/'validation.db'))
            try:
                DRValidationPolicy.__table__.create(database);DRValidationExecution.__table__.create(database)
                session=sessionmaker(bind=database)()
                policy=DRValidationPolicy(name='approval',interval_hours=24,max_backup_age_hours=48,enabled=True,require_approval=True,next_run_at=__import__('datetime').datetime.utcnow())
                session.add(policy);session.commit()
                with patch.object(BackupService,'list_backups',return_value=[{'file':backup.name,'path':str(backup),'sha256':digest}]):
                    rows=DRValidationService.run_due(session,'scheduler')
                self.assertEqual(len(rows),1);self.assertEqual(rows[0]['status'],'pending_approval')
                session.close()
            finally: database.dispose()

if __name__=='__main__': unittest.main()
