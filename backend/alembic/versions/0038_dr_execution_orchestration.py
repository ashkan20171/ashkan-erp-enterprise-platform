from alembic import op
import sqlalchemy as sa
revision='0038_dr_execution_orchestration'
down_revision='0037_dr_intelligent_runbooks'
branch_labels=None
depends_on=None

def upgrade():
    op.create_table('dr_executions',
        sa.Column('id',sa.Integer(),primary_key=True),
        sa.Column('runbook_id',sa.Integer(),sa.ForeignKey('dr_recovery_runbooks.id'),nullable=False),
        sa.Column('dr_run_id',sa.Integer(),nullable=True),sa.Column('status',sa.String(32),nullable=False),
        sa.Column('environment',sa.String(24),nullable=False),sa.Column('approved_by',sa.String(120),nullable=False),
        sa.Column('started_at',sa.DateTime(),nullable=True),sa.Column('completed_at',sa.DateTime(),nullable=True),
        sa.Column('duration_seconds',sa.Float(),nullable=False),sa.Column('summary',sa.JSON(),nullable=False),sa.Column('created_at',sa.DateTime()))
    op.create_index('ix_dr_executions_runbook_id','dr_executions',['runbook_id'])
    op.create_table('dr_execution_steps',
        sa.Column('id',sa.Integer(),primary_key=True),sa.Column('execution_id',sa.Integer(),sa.ForeignKey('dr_executions.id'),nullable=False),
        sa.Column('step_key',sa.String(60),nullable=False),sa.Column('step_name',sa.String(160),nullable=False),
        sa.Column('sequence',sa.Integer(),nullable=False),sa.Column('depends_on',sa.JSON(),nullable=False),
        sa.Column('status',sa.String(24),nullable=False),sa.Column('adapter',sa.String(60),nullable=False),
        sa.Column('duration_seconds',sa.Float(),nullable=False),sa.Column('result',sa.JSON(),nullable=False),
        sa.Column('created_at',sa.DateTime()),sa.Column('completed_at',sa.DateTime(),nullable=True))
    op.create_index('ix_dr_execution_steps_execution_id','dr_execution_steps',['execution_id'])

def downgrade():
    op.drop_index('ix_dr_execution_steps_execution_id',table_name='dr_execution_steps'); op.drop_table('dr_execution_steps')
    op.drop_index('ix_dr_executions_runbook_id',table_name='dr_executions'); op.drop_table('dr_executions')
