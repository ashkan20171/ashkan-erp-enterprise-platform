"""enterprise reliability and incident management
Revision ID: 0006_enterprise_reliability
Revises: 0005_data_governance_privacy
"""
from alembic import op
import sqlalchemy as sa
revision='0006_enterprise_reliability'; down_revision='0005_data_governance_privacy'; branch_labels=None; depends_on=None

def upgrade():
    op.create_table('reliability_incidents',
        sa.Column('id',sa.Integer(),primary_key=True), sa.Column('title',sa.String(180),nullable=False),
        sa.Column('service',sa.String(80),nullable=False), sa.Column('severity',sa.String(20),nullable=False),
        sa.Column('status',sa.String(20),nullable=False), sa.Column('owner',sa.String(80),nullable=False),
        sa.Column('description',sa.Text(),nullable=False), sa.Column('resolution',sa.Text(),nullable=False),
        sa.Column('created_at',sa.DateTime(),nullable=False), sa.Column('resolved_at',sa.DateTime(),nullable=True))
    op.create_index('ix_reliability_incidents_service','reliability_incidents',['service'])
    op.create_index('ix_reliability_incidents_status','reliability_incidents',['status'])
    op.create_index('ix_reliability_incidents_created_at','reliability_incidents',['created_at'])
    op.create_table('reliability_slo_targets',sa.Column('id',sa.Integer(),primary_key=True),
        sa.Column('service',sa.String(80),nullable=False,unique=True),sa.Column('availability_target',sa.Integer(),nullable=False),
        sa.Column('response_time_target_ms',sa.Integer(),nullable=False),sa.Column('error_budget_percent',sa.Integer(),nullable=False))

def downgrade():
    op.drop_table('reliability_slo_targets')
    op.drop_index('ix_reliability_incidents_created_at',table_name='reliability_incidents')
    op.drop_index('ix_reliability_incidents_status',table_name='reliability_incidents')
    op.drop_index('ix_reliability_incidents_service',table_name='reliability_incidents')
    op.drop_table('reliability_incidents')
