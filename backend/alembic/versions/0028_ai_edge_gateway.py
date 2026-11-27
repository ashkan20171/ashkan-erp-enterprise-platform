from alembic import op
import sqlalchemy as sa
revision='0028_ai_edge_gateway'; down_revision='0027_ai_global_load_balancing'; branch_labels=None; depends_on=None

def upgrade():
    op.create_table('ai_edge_gateway_policies',
        sa.Column('id',sa.Integer(),primary_key=True),sa.Column('name',sa.String(140),nullable=False),sa.Column('strategy',sa.String(40),nullable=False),sa.Column('dns_ttl_seconds',sa.Integer(),nullable=False),sa.Column('health_threshold',sa.Float(),nullable=False),sa.Column('latency_threshold_ms',sa.Float(),nullable=False),sa.Column('failover_enabled',sa.Boolean(),nullable=False),sa.Column('edge_enabled',sa.Boolean(),nullable=False),sa.Column('active',sa.Boolean(),nullable=False),sa.Column('created_at',sa.DateTime(),nullable=True))
    op.create_table('ai_edge_gateway_decisions',
        sa.Column('id',sa.Integer(),primary_key=True),sa.Column('policy_id',sa.Integer(),nullable=True),sa.Column('client_country',sa.String(80),nullable=False),sa.Column('client_region',sa.String(80),nullable=False),sa.Column('dns_record',sa.String(255),nullable=False),sa.Column('selected_region_id',sa.Integer(),nullable=True),sa.Column('selected_region',sa.String(120),nullable=False),sa.Column('reason',sa.String(300),nullable=False),sa.Column('score',sa.Float(),nullable=False),sa.Column('candidates',sa.JSON(),nullable=True),sa.Column('created_at',sa.DateTime(),nullable=True))
    op.create_table('ai_edge_gateway_events',
        sa.Column('id',sa.Integer(),primary_key=True),sa.Column('action',sa.String(60),nullable=False),sa.Column('region_id',sa.Integer(),nullable=True),sa.Column('detail',sa.String(700),nullable=False),sa.Column('metrics',sa.JSON(),nullable=True),sa.Column('created_at',sa.DateTime(),nullable=True))

def downgrade():
    op.drop_table('ai_edge_gateway_events'); op.drop_table('ai_edge_gateway_decisions'); op.drop_table('ai_edge_gateway_policies')
