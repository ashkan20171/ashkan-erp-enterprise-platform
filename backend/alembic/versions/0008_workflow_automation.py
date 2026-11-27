"""enterprise workflow automation"""
from alembic import op
import sqlalchemy as sa
revision='0008_workflow_automation'; down_revision='0007_event_bus_outbox'; branch_labels=None; depends_on=None

def upgrade():
    op.create_table('workflow_rules', sa.Column('id',sa.Integer(),primary_key=True), sa.Column('name',sa.String(160),nullable=False), sa.Column('event_pattern',sa.String(160),nullable=False), sa.Column('action_type',sa.String(60),nullable=False), sa.Column('action_config',sa.Text(),nullable=False,server_default='{}'), sa.Column('enabled',sa.Boolean(),nullable=False,server_default=sa.true()), sa.Column('executions',sa.Integer(),nullable=False,server_default='0'), sa.Column('failures',sa.Integer(),nullable=False,server_default='0'), sa.Column('last_executed_at',sa.DateTime(timezone=True)), sa.Column('created_at',sa.DateTime(timezone=True),nullable=False))
    op.create_index('ix_workflow_rules_name','workflow_rules',['name'],unique=True); op.create_index('ix_workflow_rules_event_pattern','workflow_rules',['event_pattern']); op.create_index('ix_workflow_rules_enabled','workflow_rules',['enabled'])
    op.create_table('workflow_executions', sa.Column('id',sa.Integer(),primary_key=True), sa.Column('rule_id',sa.Integer(),nullable=False), sa.Column('event_id',sa.String(64),nullable=False), sa.Column('event_type',sa.String(160),nullable=False), sa.Column('status',sa.String(30),nullable=False,server_default='success'), sa.Column('action_type',sa.String(60),nullable=False), sa.Column('detail',sa.Text(),nullable=False,server_default=''), sa.Column('created_at',sa.DateTime(timezone=True),nullable=False))
    op.create_index('ix_workflow_executions_rule_id','workflow_executions',['rule_id']); op.create_index('ix_workflow_executions_event_id','workflow_executions',['event_id']); op.create_index('ix_workflow_executions_event_type','workflow_executions',['event_type']); op.create_index('ix_workflow_executions_status','workflow_executions',['status']); op.create_index('ix_workflow_executions_created_at','workflow_executions',['created_at'])

def downgrade():
    op.drop_table('workflow_executions'); op.drop_table('workflow_rules')
