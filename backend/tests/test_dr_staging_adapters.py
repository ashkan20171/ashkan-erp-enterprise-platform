import hashlib
import os
import sqlite3
import tempfile
import unittest
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.app.core.config import settings
from backend.app.models.disaster_recovery_orchestrator import DisasterRecoveryPlan, DisasterRecoveryRun
from backend.app.models.dr_staging_adapter import DRStagingAdapterExecution
from backend.app.services.dr_staging_adapters import CONFIRMATION, DRStagingAdapters

class DRStagingAdapterTests(unittest.TestCase):
    def test_sqlite_restore_requires_confirmation_and_creates_isolated_copy(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            backup_dir = root / 'backups'
            staging_dir = root / 'staging'
            backup_dir.mkdir()
            backup = backup_dir / 'ashkanerp-test.sqlite3'
            with sqlite3.connect(backup) as conn:
                conn.execute('CREATE TABLE sample (id INTEGER PRIMARY KEY, value TEXT)')
                conn.execute("INSERT INTO sample(value) VALUES ('verified')")
                conn.commit()
            digest = hashlib.sha256(backup.read_bytes()).hexdigest()
            previous_backup_dir = settings.backup_dir
            settings.backup_dir = str(backup_dir)
            os.environ['DR_STAGING_ENABLED'] = 'true'
            os.environ['DR_STAGING_ROOT'] = str(staging_dir)
            database = create_engine('sqlite:///:memory:')
            try:
                for model in (DisasterRecoveryPlan, DisasterRecoveryRun, DRStagingAdapterExecution):
                    model.__table__.create(database)
                session = sessionmaker(bind=database)()
                plan = DisasterRecoveryPlan(name='test', description='', environment='simulation', target_rto_seconds=30, target_rpo_seconds=30, require_approval=False, enabled=True, steps=[])
                session.add(plan); session.commit()
                run = DisasterRecoveryRun(plan_id=plan.id, status='completed', mode='simulation', backup_file=backup.name, backup_sha256=digest, preflight={'backup_verified': True}, results={})
                session.add(run); session.commit()
                with self.assertRaises(ValueError):
                    DRStagingAdapters.restore_to_staging(session, run.id, 'admin', True, 'wrong')
                execution = DRStagingAdapters.restore_to_staging(session, run.id, 'admin', True, CONFIRMATION)
                target = Path(execution.target_reference)
                self.assertTrue(target.is_file())
                self.assertEqual(execution.status, 'completed')
                with sqlite3.connect(target) as conn:
                    self.assertEqual(conn.execute('PRAGMA integrity_check').fetchone()[0], 'ok')
                    self.assertEqual(conn.execute('SELECT value FROM sample').fetchone()[0], 'verified')
                self.assertEqual(session.query(DRStagingAdapterExecution).count(), 1)
                session.close()
            finally:
                database.dispose()
                settings.backup_dir = previous_backup_dir
                os.environ.pop('DR_STAGING_ENABLED', None)
                os.environ.pop('DR_STAGING_ROOT', None)

if __name__ == '__main__':
    unittest.main()
