"""bpm intelligence
Revision ID: 0013_bpm_intelligence
Revises: 0012_enterprise_bpmn_runtime
"""
from alembic import op
import sqlalchemy as sa
revision='0013_bpm_intelligence'; down_revision='0012_enterprise_bpmn_runtime'; branch_labels=None; depends_on=None

def upgrade():
    op.create_table('human_tasks',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('instance_id',sa.Integer(),sa.ForeignKey('process_instances.id',ondelete='CASCADE'),nullable=False),sa.Column('node_id',sa.String(120),nullable=False),sa.Column('title',sa.String(200),nullable=False),sa.Column('status',sa.String(30),nullable=False,server_default='pending'),sa.Column('assignment_type',sa.String(30),nullable=False,server_default='role'),sa.Column('assignee',sa.String(120)),sa.Column('form_schema',sa.JSON()),sa.Column('form_data',sa.JSON()),sa.Column('due_at',sa.DateTime()),sa.Column('completed_at',sa.DateTime()),sa.Column('created_at',sa.DateTime(),nullable=False))
    op.create_table('process_slas',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('instance_id',sa.Integer(),sa.ForeignKey('process_instances.id',ondelete='CASCADE'),nullable=False),sa.Column('node_id',sa.String(120)),sa.Column('target_minutes',sa.Integer(),nullable=False,server_default='1440'),sa.Column('warning_percent',sa.Integer(),nullable=False,server_default='80'),sa.Column('status',sa.String(30),nullable=False,server_default='on_track'),sa.Column('warning_sent',sa.Boolean(),nullable=False,server_default=sa.false()),sa.Column('breached_at',sa.DateTime()),sa.Column('created_at',sa.DateTime(),nullable=False))
    op.create_table('process_escalations',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('instance_id',sa.Integer(),sa.ForeignKey('process_instances.id',ondelete='CASCADE'),nullable=False),sa.Column('node_id',sa.String(120)),sa.Column('level',sa.Integer(),nullable=False,server_default='1'),sa.Column('target_type',sa.String(30),nullable=False,server_default='role'),sa.Column('target',sa.String(120),nullable=False),sa.Column('reason',sa.Text(),nullable=False),sa.Column('status',sa.String(30),nullable=False,server_default='open'),sa.Column('created_at',sa.DateTime(),nullable=False))

def downgrade():
    op.drop_table('process_escalations'); op.drop_table('process_slas'); op.drop_table('human_tasks')
