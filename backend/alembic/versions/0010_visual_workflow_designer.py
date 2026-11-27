"""visual workflow designer
Revision ID: 0010_visual_workflow_designer
Revises: 0009_process_orchestration
"""
from alembic import op
import sqlalchemy as sa
revision='0010_visual_workflow_designer'; down_revision='0009_process_orchestration'; branch_labels=None; depends_on=None

def upgrade():
    op.add_column('process_definitions', sa.Column('graph', sa.JSON(), nullable=True))
    op.add_column('process_definitions', sa.Column('designer_version', sa.String(20), server_default='1.0'))

def downgrade():
    op.drop_column('process_definitions','designer_version')
    op.drop_column('process_definitions','graph')
