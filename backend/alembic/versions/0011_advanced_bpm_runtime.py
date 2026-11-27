"""advanced BPM runtime
Revision ID: 0011_advanced_bpm_runtime
Revises: 0010_visual_workflow_designer
"""
from alembic import op
import sqlalchemy as sa
revision='0011_advanced_bpm_runtime'; down_revision='0010_visual_workflow_designer'; branch_labels=None; depends_on=None

def upgrade():
    with op.batch_alter_table('process_approvals', schema=None) as batch:
        batch.alter_column('stage_id', existing_type=sa.Integer(), nullable=True)
        batch.add_column(sa.Column('node_id', sa.String(120), nullable=True))

def downgrade():
    with op.batch_alter_table('process_approvals', schema=None) as batch:
        batch.drop_column('node_id')
        batch.alter_column('stage_id', existing_type=sa.Integer(), nullable=False)
