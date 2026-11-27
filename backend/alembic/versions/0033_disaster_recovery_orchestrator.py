from alembic import op
import sqlalchemy as sa
revision = '0033_disaster_recovery_orchestrator'
down_revision = '0032_ai_global_resilience'
branch_labels = None
depends_on = None

def upgrade():
    op.create_table('disaster_recovery_plans',
        sa.Column('id',sa.Integer(),primary_key=True),sa.Column('name',sa.String(160),nullable=False),
        sa.Column('description',sa.String(700),nullable=False),sa.Column('environment',sa.String(24),nullable=False),
        sa.Column('target_rto_seconds',sa.Integer(),nullable=False),sa.Column('target_rpo_seconds',sa.Integer(),nullable=False),
        sa.Column('require_approval',sa.Boolean(),nullable=False),sa.Column('enabled',sa.Boolean(),nullable=False),
        sa.Column('steps',sa.JSON(),nullable=False),sa.Column('created_at',sa.DateTime()))
    op.create_table('disaster_recovery_runs',
        sa.Column('id',sa.Integer(),primary_key=True),sa.Column('plan_id',sa.Integer(),sa.ForeignKey('disaster_recovery_plans.id'),nullable=False),
        sa.Column('status',sa.String(32),nullable=False),sa.Column('mode',sa.String(24),nullable=False),
        sa.Column('backup_file',sa.String(255),nullable=False),sa.Column('backup_sha256',sa.String(64),nullable=False),
        sa.Column('preflight',sa.JSON(),nullable=False),sa.Column('results',sa.JSON(),nullable=False),
        sa.Column('rto_seconds',sa.Float(),nullable=False),sa.Column('rpo_seconds',sa.Float(),nullable=False),
        sa.Column('approved_by',sa.String(120),nullable=False),sa.Column('started_at',sa.DateTime()),
        sa.Column('completed_at',sa.DateTime()),sa.Column('created_at',sa.DateTime()))
    op.create_table('disaster_recovery_step_runs',
        sa.Column('id',sa.Integer(),primary_key=True),sa.Column('run_id',sa.Integer(),sa.ForeignKey('disaster_recovery_runs.id'),nullable=False),
        sa.Column('step_key',sa.String(50),nullable=False),sa.Column('step_name',sa.String(120),nullable=False),
        sa.Column('sequence',sa.Integer(),nullable=False),sa.Column('status',sa.String(24),nullable=False),
        sa.Column('detail',sa.String(700),nullable=False),sa.Column('duration_seconds',sa.Float(),nullable=False),
        sa.Column('checks',sa.JSON(),nullable=False),sa.Column('created_at',sa.DateTime()))
    op.create_index('ix_disaster_recovery_step_runs_run_id','disaster_recovery_step_runs',['run_id'])

def downgrade():
    op.drop_index('ix_disaster_recovery_step_runs_run_id',table_name='disaster_recovery_step_runs')
    op.drop_table('disaster_recovery_step_runs')
    op.drop_table('disaster_recovery_runs')
    op.drop_table('disaster_recovery_plans')
