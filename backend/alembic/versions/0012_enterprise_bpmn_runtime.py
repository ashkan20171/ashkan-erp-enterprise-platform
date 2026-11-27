"""enterprise BPMN runtime 2.0
Revision ID: 0012_enterprise_bpmn_runtime
Revises: 0011_advanced_bpm_runtime
"""
from alembic import op
import sqlalchemy as sa
revision='0012_enterprise_bpmn_runtime'; down_revision='0011_advanced_bpm_runtime'; branch_labels=None; depends_on=None

def upgrade():
    with op.batch_alter_table('process_definitions') as b:
        b.add_column(sa.Column('max_retry_attempts', sa.Integer(), nullable=False, server_default='3'))
        b.add_column(sa.Column('escalation_enabled', sa.Boolean(), nullable=False, server_default=sa.true()))
    op.create_table('process_node_executions',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('instance_id', sa.Integer(), sa.ForeignKey('process_instances.id', ondelete='CASCADE'), nullable=False),
        sa.Column('node_id', sa.String(120), nullable=False), sa.Column('node_type', sa.String(40), nullable=False),
        sa.Column('branch_key', sa.String(120)), sa.Column('status', sa.String(30), nullable=False, server_default='completed'),
        sa.Column('attempt', sa.Integer(), nullable=False, server_default='1'), sa.Column('detail', sa.JSON()),
        sa.Column('started_at', sa.DateTime(), nullable=False), sa.Column('completed_at', sa.DateTime()))
    op.create_table('process_subprocess_runs',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('parent_instance_id', sa.Integer(), sa.ForeignKey('process_instances.id', ondelete='CASCADE'), nullable=False),
        sa.Column('child_instance_id', sa.Integer(), sa.ForeignKey('process_instances.id', ondelete='CASCADE'), nullable=False),
        sa.Column('node_id', sa.String(120), nullable=False), sa.Column('status', sa.String(30), nullable=False, server_default='running'),
        sa.Column('created_at', sa.DateTime(), nullable=False))

def downgrade():
    op.drop_table('process_subprocess_runs'); op.drop_table('process_node_executions')
    with op.batch_alter_table('process_definitions') as b:
        b.drop_column('escalation_enabled'); b.drop_column('max_retry_attempts')
