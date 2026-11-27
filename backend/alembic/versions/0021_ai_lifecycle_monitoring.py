"""enterprise ai lifecycle, drift and incident management
Revision ID: 0021_ai_lifecycle_monitoring
Revises: 0020_ai_risk_compliance
"""
from alembic import op
import sqlalchemy as sa
revision='0021_ai_lifecycle_monitoring'; down_revision='0020_ai_risk_compliance'; branch_labels=None; depends_on=None

def upgrade():
    op.create_table('ai_model_lifecycle',
        sa.Column('id',sa.Integer(),primary_key=True),sa.Column('model_id',sa.Integer(),nullable=True),sa.Column('version',sa.String(80),nullable=False,server_default='1.0.0'),sa.Column('owner',sa.String(160),nullable=False,server_default='AI Governance'),sa.Column('status',sa.String(40),nullable=False,server_default='draft'),sa.Column('approval_status',sa.String(40),nullable=False,server_default='pending'),sa.Column('deployment_environment',sa.String(40),nullable=False,server_default='staging'),sa.Column('approved_by',sa.String(160),nullable=True),sa.Column('deployed_at',sa.DateTime(),nullable=True),sa.Column('created_at',sa.DateTime(),nullable=False))
    op.create_table('ai_drift_monitors',
        sa.Column('id',sa.Integer(),primary_key=True),sa.Column('model_id',sa.Integer(),nullable=True),sa.Column('drift_score',sa.Float(),nullable=False,server_default='0'),sa.Column('bias_score',sa.Float(),nullable=False,server_default='0'),sa.Column('data_quality_score',sa.Float(),nullable=False,server_default='100'),sa.Column('threshold',sa.Float(),nullable=False,server_default='30'),sa.Column('status',sa.String(30),nullable=False,server_default='healthy'),sa.Column('metrics',sa.JSON(),nullable=False),sa.Column('created_at',sa.DateTime(),nullable=False))
    op.create_table('ai_incidents',
        sa.Column('id',sa.Integer(),primary_key=True),sa.Column('model_id',sa.Integer(),nullable=True),sa.Column('title',sa.String(240),nullable=False),sa.Column('category',sa.String(80),nullable=False,server_default='model'),sa.Column('severity',sa.String(30),nullable=False,server_default='medium'),sa.Column('status',sa.String(30),nullable=False,server_default='open'),sa.Column('root_cause',sa.String(500),nullable=False,server_default=''),sa.Column('containment',sa.String(500),nullable=False,server_default=''),sa.Column('details',sa.JSON(),nullable=False),sa.Column('created_at',sa.DateTime(),nullable=False),sa.Column('resolved_at',sa.DateTime(),nullable=True))

def downgrade():
    op.drop_table('ai_incidents'); op.drop_table('ai_drift_monitors'); op.drop_table('ai_model_lifecycle')
