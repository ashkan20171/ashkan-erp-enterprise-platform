from alembic import op
import sqlalchemy as sa
revision = '0032_ai_global_resilience'
down_revision = '0031_ai_global_self_healing'
branch_labels = None
depends_on = None

def upgrade():
    op.create_table('ai_resilience_policies',
        sa.Column('id', sa.Integer(), primary_key=True), sa.Column('name', sa.String(140), nullable=False),
        sa.Column('enabled', sa.Boolean(), nullable=False), sa.Column('environment', sa.String(24), nullable=False),
        sa.Column('allowed_faults', sa.JSON(), nullable=False), sa.Column('allowed_region_ids', sa.JSON(), nullable=False),
        sa.Column('max_intensity', sa.Float(), nullable=False), sa.Column('max_blast_radius', sa.Float(), nullable=False),
        sa.Column('require_approval', sa.Boolean(), nullable=False), sa.Column('rto_target_seconds', sa.Integer(), nullable=False),
        sa.Column('rpo_target_seconds', sa.Integer(), nullable=False), sa.Column('created_at', sa.DateTime()))
    op.create_table('ai_chaos_experiments',
        sa.Column('id', sa.Integer(), primary_key=True), sa.Column('policy_id', sa.Integer(), sa.ForeignKey('ai_resilience_policies.id'), nullable=True),
        sa.Column('name', sa.String(160), nullable=False), sa.Column('fault_type', sa.String(40), nullable=False),
        sa.Column('target_region_id', sa.Integer(), nullable=True), sa.Column('intensity', sa.Float(), nullable=False),
        sa.Column('duration_seconds', sa.Integer(), nullable=False), sa.Column('blast_radius', sa.Float(), nullable=False),
        sa.Column('status', sa.String(30), nullable=False), sa.Column('simulation_only', sa.Boolean(), nullable=False),
        sa.Column('baseline', sa.JSON(), nullable=False), sa.Column('results', sa.JSON(), nullable=False),
        sa.Column('safety_checks', sa.JSON(), nullable=False), sa.Column('created_at', sa.DateTime()),
        sa.Column('started_at', sa.DateTime()), sa.Column('completed_at', sa.DateTime()))
    op.create_table('ai_resilience_drills',
        sa.Column('id', sa.Integer(), primary_key=True), sa.Column('name', sa.String(160), nullable=False),
        sa.Column('drill_type', sa.String(40), nullable=False), sa.Column('status', sa.String(24), nullable=False),
        sa.Column('rto_seconds', sa.Float(), nullable=False), sa.Column('rpo_seconds', sa.Float(), nullable=False),
        sa.Column('target_rto_seconds', sa.Integer(), nullable=False), sa.Column('target_rpo_seconds', sa.Integer(), nullable=False),
        sa.Column('score', sa.Float(), nullable=False), sa.Column('findings', sa.JSON(), nullable=False), sa.Column('created_at', sa.DateTime()))

def downgrade():
    op.drop_table('ai_resilience_drills')
    op.drop_table('ai_chaos_experiments')
    op.drop_table('ai_resilience_policies')
