from alembic import op
import sqlalchemy as sa
revision='0037_dr_intelligent_runbooks'
down_revision='0036_dr_predictive_intelligence'
branch_labels=None
depends_on=None
def upgrade():
    op.create_table('dr_recovery_runbooks',
        sa.Column('id',sa.Integer(),primary_key=True),sa.Column('name',sa.String(160),nullable=False),
        sa.Column('incident_type',sa.String(40),nullable=False),sa.Column('status',sa.String(24),nullable=False),
        sa.Column('approval_required',sa.Boolean(),nullable=False),sa.Column('approved_by',sa.String(120),nullable=False),
        sa.Column('steps',sa.JSON(),nullable=False),sa.Column('dependencies',sa.JSON(),nullable=False),
        sa.Column('resource_estimate',sa.JSON(),nullable=False),sa.Column('estimated_rto_seconds',sa.Integer(),nullable=False),
        sa.Column('estimated_rpo_seconds',sa.Integer(),nullable=False),sa.Column('source_assessment_id',sa.Integer(),nullable=True),sa.Column('created_at',sa.DateTime()))
    op.create_table('dr_runbook_simulations',
        sa.Column('id',sa.Integer(),primary_key=True),sa.Column('runbook_id',sa.Integer(),nullable=False,index=True),
        sa.Column('scenario',sa.String(40),nullable=False),sa.Column('status',sa.String(24),nullable=False),
        sa.Column('estimated_rto_seconds',sa.Integer(),nullable=False),sa.Column('estimated_rpo_seconds',sa.Integer(),nullable=False),
        sa.Column('cpu_cores',sa.Float(),nullable=False),sa.Column('memory_gb',sa.Float(),nullable=False),
        sa.Column('storage_gb',sa.Float(),nullable=False),sa.Column('findings',sa.JSON(),nullable=False),sa.Column('created_at',sa.DateTime()))
def downgrade():
    op.drop_table('dr_runbook_simulations');op.drop_table('dr_recovery_runbooks')
