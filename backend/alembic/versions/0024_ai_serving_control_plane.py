"""enterprise ai model serving control plane
Revision ID: 0024_ai_serving_control_plane
Revises: 0023_ai_experiments
"""
from alembic import op
import sqlalchemy as sa
revision='0024_ai_serving_control_plane'; down_revision='0023_ai_experiments'; branch_labels=None; depends_on=None

def upgrade():
    op.create_table('ai_service_endpoints',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('name',sa.String(160),nullable=False),sa.Column('model_id',sa.Integer(),nullable=True),sa.Column('version_id',sa.Integer(),nullable=True),sa.Column('environment',sa.String(40),nullable=False,server_default='production'),sa.Column('strategy',sa.String(40),nullable=False,server_default='standard'),sa.Column('traffic_percent',sa.Float(),nullable=False,server_default='100'),sa.Column('replicas',sa.Integer(),nullable=False,server_default='1'),sa.Column('status',sa.String(40),nullable=False,server_default='healthy'),sa.Column('enabled',sa.Boolean(),nullable=False,server_default=sa.true()),sa.Column('endpoint_url',sa.String(300),nullable=True),sa.Column('created_at',sa.DateTime(),nullable=False))
    op.create_table('ai_serving_probes',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('endpoint_id',sa.Integer(),nullable=False),sa.Column('latency_ms',sa.Float(),nullable=False,server_default='0'),sa.Column('error_rate',sa.Float(),nullable=False,server_default='0'),sa.Column('saturation',sa.Float(),nullable=False,server_default='0'),sa.Column('health',sa.String(40),nullable=False,server_default='healthy'),sa.Column('metrics',sa.JSON(),nullable=False),sa.Column('created_at',sa.DateTime(),nullable=False))
    op.create_table('ai_serving_actions',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('endpoint_id',sa.Integer(),nullable=False),sa.Column('action',sa.String(50),nullable=False),sa.Column('detail',sa.String(500),nullable=False,server_default=''),sa.Column('created_at',sa.DateTime(),nullable=False))

def downgrade():
    op.drop_table('ai_serving_actions'); op.drop_table('ai_serving_probes'); op.drop_table('ai_service_endpoints')
