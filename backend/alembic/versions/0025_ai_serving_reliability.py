"""AI serving reliability, autoscaling and failover
Revision ID: 0025_ai_serving_reliability
Revises: 0024_ai_serving_control_plane
"""
from alembic import op
import sqlalchemy as sa
revision='0025_ai_serving_reliability'; down_revision='0024_ai_serving_control_plane'; branch_labels=None; depends_on=None
def upgrade():
    op.create_table('ai_serving_reliability_policies',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('endpoint_id',sa.Integer(),nullable=False),sa.Column('min_replicas',sa.Integer(),server_default='1'),sa.Column('max_replicas',sa.Integer(),server_default='10'),sa.Column('target_latency_ms',sa.Float(),server_default='800'),sa.Column('target_error_rate',sa.Float(),server_default='2'),sa.Column('target_saturation',sa.Float(),server_default='70'),sa.Column('scale_up_step',sa.Integer(),server_default='1'),sa.Column('scale_down_step',sa.Integer(),server_default='1'),sa.Column('enabled',sa.Boolean(),server_default=sa.true()),sa.Column('created_at',sa.DateTime(),nullable=False))
    op.create_table('ai_serving_slos',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('endpoint_id',sa.Integer(),nullable=False),sa.Column('availability_target',sa.Float(),server_default='99.9'),sa.Column('latency_target_ms',sa.Float(),server_default='800'),sa.Column('error_budget_percent',sa.Float(),server_default='0.1'),sa.Column('current_error_rate',sa.Float(),server_default='0'),sa.Column('current_latency_ms',sa.Float(),server_default='0'),sa.Column('compliance',sa.String(30),server_default='healthy'),sa.Column('created_at',sa.DateTime(),nullable=False))
    op.create_table('ai_serving_incidents',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('endpoint_id',sa.Integer(),nullable=False),sa.Column('severity',sa.String(20),server_default='medium'),sa.Column('category',sa.String(60),server_default='reliability'),sa.Column('status',sa.String(30),server_default='open'),sa.Column('detail',sa.String(600),server_default=''),sa.Column('created_at',sa.DateTime(),nullable=False))
    op.create_table('ai_serving_failovers',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('endpoint_id',sa.Integer(),nullable=False),sa.Column('fallback_endpoint_id',sa.Integer(),nullable=True),sa.Column('circuit_state',sa.String(20),server_default='closed'),sa.Column('failure_threshold',sa.Integer(),server_default='3'),sa.Column('consecutive_failures',sa.Integer(),server_default='0'),sa.Column('enabled',sa.Boolean(),server_default=sa.true()),sa.Column('created_at',sa.DateTime(),nullable=False))
def downgrade():
    op.drop_table('ai_serving_failovers'); op.drop_table('ai_serving_incidents'); op.drop_table('ai_serving_slos'); op.drop_table('ai_serving_reliability_policies')
