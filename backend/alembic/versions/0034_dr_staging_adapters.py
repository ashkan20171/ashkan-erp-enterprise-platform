from alembic import op
import sqlalchemy as sa
revision = '0034_dr_staging_adapters'
down_revision = '0033_disaster_recovery_orchestrator'
branch_labels = None
depends_on = None

def upgrade():
    op.create_table('dr_staging_adapter_executions',
        sa.Column('id',sa.Integer(),primary_key=True),
        sa.Column('run_id',sa.Integer(),sa.ForeignKey('disaster_recovery_runs.id'),nullable=False),
        sa.Column('adapter',sa.String(40),nullable=False),
        sa.Column('target_environment',sa.String(24),nullable=False),
        sa.Column('target_reference',sa.String(255),nullable=False),
        sa.Column('status',sa.String(24),nullable=False),
        sa.Column('approved_by',sa.String(120),nullable=False),
        sa.Column('duration_seconds',sa.Float(),nullable=False),
        sa.Column('result',sa.JSON(),nullable=False),
        sa.Column('created_at',sa.DateTime()))
    op.create_index('ix_dr_staging_adapter_executions_run_id','dr_staging_adapter_executions',['run_id'])

def downgrade():
    op.drop_index('ix_dr_staging_adapter_executions_run_id',table_name='dr_staging_adapter_executions')
    op.drop_table('dr_staging_adapter_executions')
