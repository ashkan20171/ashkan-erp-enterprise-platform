"""advanced bpm intelligence
Revision ID: 0014_bpm_intelligence_advanced
Revises: 0013_bpm_intelligence
"""
from alembic import op
import sqlalchemy as sa
revision='0014_bpm_intelligence_advanced'; down_revision='0013_bpm_intelligence'; branch_labels=None; depends_on=None

def upgrade():
    op.create_table('task_delegations',
        sa.Column('id',sa.Integer(),primary_key=True),
        sa.Column('task_id',sa.Integer(),sa.ForeignKey('human_tasks.id',ondelete='CASCADE'),nullable=False),
        sa.Column('from_user',sa.String(120),nullable=False), sa.Column('to_user',sa.String(120),nullable=False),
        sa.Column('reason',sa.Text(),nullable=True), sa.Column('active',sa.Boolean(),nullable=False,server_default=sa.true()),
        sa.Column('created_at',sa.DateTime(),nullable=False))
    op.create_table('approval_policies',
        sa.Column('id',sa.Integer(),primary_key=True), sa.Column('node_id',sa.String(120),unique=True,nullable=False),
        sa.Column('mode',sa.String(30),nullable=False,server_default='single'), sa.Column('required_count',sa.Integer(),nullable=False,server_default='1'),
        sa.Column('approver_role',sa.String(80),nullable=True), sa.Column('delegation_allowed',sa.Boolean(),nullable=False,server_default=sa.true()),
        sa.Column('config',sa.JSON(),nullable=True), sa.Column('enabled',sa.Boolean(),nullable=False,server_default=sa.true()),
        sa.Column('updated_at',sa.DateTime(),nullable=False))

def downgrade():
    op.drop_table('approval_policies'); op.drop_table('task_delegations')
