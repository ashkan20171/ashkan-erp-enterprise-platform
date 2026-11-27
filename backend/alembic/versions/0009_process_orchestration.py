"""process orchestration
Revision ID: 0009_process_orchestration
Revises: 0008_workflow_automation
"""
from alembic import op
import sqlalchemy as sa
revision='0009_process_orchestration'; down_revision='0008_workflow_automation'; branch_labels=None; depends_on=None

def upgrade():
    op.create_table('process_definitions',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('name',sa.String(160),nullable=False),sa.Column('event_pattern',sa.String(160),nullable=False),sa.Column('execution_mode',sa.String(20),server_default='sequential'),sa.Column('enabled',sa.Boolean(),server_default=sa.true()),sa.Column('sla_minutes',sa.Integer(),server_default='1440'),sa.Column('created_at',sa.DateTime(),nullable=False))
    op.create_table('process_stages',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('process_id',sa.Integer(),sa.ForeignKey('process_definitions.id',ondelete='CASCADE'),nullable=False),sa.Column('name',sa.String(160),nullable=False),sa.Column('stage_order',sa.Integer(),server_default='1'),sa.Column('stage_type',sa.String(30),server_default='approval'),sa.Column('approver_role',sa.String(80),server_default='manager'),sa.Column('timeout_minutes',sa.Integer(),server_default='1440'),sa.Column('escalation_role',sa.String(80)),sa.Column('condition',sa.JSON()),sa.Column('action_config',sa.JSON()))
    op.create_table('process_instances',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('process_id',sa.Integer(),sa.ForeignKey('process_definitions.id'),nullable=False),sa.Column('event_id',sa.String(120),nullable=False),sa.Column('event_type',sa.String(160),nullable=False),sa.Column('status',sa.String(30),server_default='running'),sa.Column('current_stage',sa.Integer(),server_default='1'),sa.Column('started_at',sa.DateTime(),nullable=False),sa.Column('due_at',sa.DateTime()),sa.Column('completed_at',sa.DateTime()),sa.Column('context',sa.JSON()))
    op.create_table('process_approvals',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('instance_id',sa.Integer(),sa.ForeignKey('process_instances.id',ondelete='CASCADE'),nullable=False),sa.Column('stage_id',sa.Integer(),sa.ForeignKey('process_stages.id'),nullable=False),sa.Column('status',sa.String(30),server_default='pending'),sa.Column('decision_by',sa.String(120)),sa.Column('comment',sa.Text()),sa.Column('decided_at',sa.DateTime()),sa.Column('escalated',sa.Boolean(),server_default=sa.false()),sa.Column('created_at',sa.DateTime(),nullable=False))

def downgrade():
    op.drop_table('process_approvals'); op.drop_table('process_instances'); op.drop_table('process_stages'); op.drop_table('process_definitions')
