from alembic import op
import sqlalchemy as sa
revision='0027_ai_global_load_balancing'; down_revision='0026_ai_global_traffic'; branch_labels=None; depends_on=None

def upgrade():
    op.add_column('ai_global_regions', sa.Column('country', sa.String(length=80), nullable=False, server_default=''))
    op.add_column('ai_global_regions', sa.Column('continent', sa.String(length=80), nullable=False, server_default=''))
    op.add_column('ai_global_regions', sa.Column('latitude', sa.Float(), nullable=False, server_default='0'))
    op.add_column('ai_global_regions', sa.Column('longitude', sa.Float(), nullable=False, server_default='0'))
    op.create_table('ai_global_lb_policies',
        sa.Column('id',sa.Integer(),primary_key=True),sa.Column('name',sa.String(140),nullable=False),sa.Column('strategy',sa.String(40),nullable=False),sa.Column('sticky_sessions',sa.Boolean(),nullable=False),sa.Column('active_active',sa.Boolean(),nullable=False),sa.Column('failback_enabled',sa.Boolean(),nullable=False),sa.Column('latency_weight',sa.Float(),nullable=False),sa.Column('capacity_weight',sa.Float(),nullable=False),sa.Column('health_weight',sa.Float(),nullable=False),sa.Column('active',sa.Boolean(),nullable=False),sa.Column('created_at',sa.DateTime(),nullable=True))
    op.create_table('ai_global_routing_decisions',
        sa.Column('id',sa.Integer(),primary_key=True),sa.Column('policy_id',sa.Integer(),nullable=True),sa.Column('source_region',sa.String(80),nullable=False),sa.Column('source_country',sa.String(80),nullable=False),sa.Column('selected_region_id',sa.Integer(),nullable=True),sa.Column('selected_region',sa.String(120),nullable=False),sa.Column('reason',sa.String(300),nullable=False),sa.Column('score',sa.Float(),nullable=False),sa.Column('candidates',sa.JSON(),nullable=True),sa.Column('created_at',sa.DateTime(),nullable=True))

def downgrade():
    op.drop_table('ai_global_routing_decisions'); op.drop_table('ai_global_lb_policies')
    op.drop_column('ai_global_regions','longitude'); op.drop_column('ai_global_regions','latitude'); op.drop_column('ai_global_regions','continent'); op.drop_column('ai_global_regions','country')
