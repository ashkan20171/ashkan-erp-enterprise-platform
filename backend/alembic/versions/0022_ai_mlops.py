"""enterprise ai mlops model operations
Revision ID: 0022_ai_mlops
Revises: 0021_ai_lifecycle_monitoring
"""
from alembic import op
import sqlalchemy as sa
revision='0022_ai_mlops'; down_revision='0021_ai_lifecycle_monitoring'; branch_labels=None; depends_on=None

def upgrade():
    op.create_table('ai_model_versions',
      sa.Column('id',sa.Integer(),primary_key=True),sa.Column('model_id',sa.Integer(),nullable=True),sa.Column('version',sa.String(80),nullable=False),sa.Column('artifact_uri',sa.String(500),nullable=False,server_default=''),sa.Column('status',sa.String(40),nullable=False,server_default='registered'),sa.Column('evaluation_score',sa.Float(),nullable=False,server_default='0'),sa.Column('created_by',sa.String(160),nullable=False,server_default='AI Platform'),sa.Column('created_at',sa.DateTime(),nullable=False))
    op.create_table('ai_model_deployments',
      sa.Column('id',sa.Integer(),primary_key=True),sa.Column('model_id',sa.Integer(),nullable=True),sa.Column('version_id',sa.Integer(),nullable=False),sa.Column('environment',sa.String(40),nullable=False,server_default='staging'),sa.Column('strategy',sa.String(40),nullable=False,server_default='standard'),sa.Column('traffic_percent',sa.Float(),nullable=False,server_default='100'),sa.Column('status',sa.String(40),nullable=False,server_default='active'),sa.Column('deployed_at',sa.DateTime(),nullable=False),sa.Column('rollback_of',sa.Integer(),nullable=True))
    op.create_table('ai_model_evaluations',
      sa.Column('id',sa.Integer(),primary_key=True),sa.Column('model_id',sa.Integer(),nullable=True),sa.Column('version_id',sa.Integer(),nullable=False),sa.Column('accuracy',sa.Float(),nullable=False,server_default='0'),sa.Column('safety',sa.Float(),nullable=False,server_default='0'),sa.Column('latency_ms',sa.Float(),nullable=False,server_default='0'),sa.Column('drift_score',sa.Float(),nullable=False,server_default='0'),sa.Column('overall_score',sa.Float(),nullable=False,server_default='0'),sa.Column('decision',sa.String(30),nullable=False,server_default='review'),sa.Column('metrics',sa.JSON(),nullable=False),sa.Column('created_at',sa.DateTime(),nullable=False))

def downgrade():
    op.drop_table('ai_model_evaluations'); op.drop_table('ai_model_deployments'); op.drop_table('ai_model_versions')
