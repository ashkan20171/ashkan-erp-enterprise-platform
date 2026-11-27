from alembic import op
import sqlalchemy as sa
revision = '0035_dr_validation_continuous'
down_revision = '0034_dr_staging_adapters'
branch_labels = None
depends_on = None

def upgrade():
    op.create_table('dr_validation_policies',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('name', sa.String(140), nullable=False),
        sa.Column('interval_hours', sa.Integer(), nullable=False),
        sa.Column('max_backup_age_hours', sa.Integer(), nullable=False),
        sa.Column('enabled', sa.Boolean(), nullable=False),
        sa.Column('require_approval', sa.Boolean(), nullable=False),
        sa.Column('last_run_at', sa.DateTime(), nullable=True),
        sa.Column('next_run_at', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True))
    op.create_table('dr_validation_executions',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('policy_id', sa.Integer(), sa.ForeignKey('dr_validation_policies.id'), nullable=True),
        sa.Column('backup_file', sa.String(255), nullable=False),
        sa.Column('backup_sha256', sa.String(64), nullable=False),
        sa.Column('status', sa.String(24), nullable=False),
        sa.Column('format', sa.String(24), nullable=False),
        sa.Column('rto_seconds', sa.Float(), nullable=False),
        sa.Column('rpo_seconds', sa.Float(), nullable=False),
        sa.Column('source_table_count', sa.Integer(), nullable=False),
        sa.Column('restored_table_count', sa.Integer(), nullable=False),
        sa.Column('source_row_count', sa.Integer(), nullable=False),
        sa.Column('restored_row_count', sa.Integer(), nullable=False),
        sa.Column('result', sa.JSON(), nullable=False),
        sa.Column('executed_by', sa.String(120), nullable=False),
        sa.Column('started_at', sa.DateTime(), nullable=True),
        sa.Column('completed_at', sa.DateTime(), nullable=True))
    op.create_index('ix_dr_validation_executions_policy_id','dr_validation_executions',['policy_id'])

def downgrade():
    op.drop_index('ix_dr_validation_executions_policy_id', table_name='dr_validation_executions')
    op.drop_table('dr_validation_executions')
    op.drop_table('dr_validation_policies')
