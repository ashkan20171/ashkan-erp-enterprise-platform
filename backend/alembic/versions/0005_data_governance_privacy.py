"""enterprise data governance and privacy
Revision ID: 0005_data_governance_privacy
Revises: 0004_audit_threat_intelligence
"""
from alembic import op
import sqlalchemy as sa
revision='0005_data_governance_privacy'; down_revision='0004_audit_threat_intelligence'; branch_labels=None; depends_on=None
def upgrade():
    op.create_table('data_governance_policies',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('retention_days',sa.Integer(),nullable=False),sa.Column('quality_threshold',sa.Integer(),nullable=False),sa.Column('classify_customer_data',sa.Boolean(),nullable=False),sa.Column('classify_financial_data',sa.Boolean(),nullable=False),sa.Column('created_at',sa.DateTime(),nullable=False),sa.Column('updated_at',sa.DateTime(),nullable=False))
    op.create_table('data_quality_issues',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('entity',sa.String(80),nullable=False),sa.Column('record_ref',sa.String(160),nullable=False),sa.Column('issue_type',sa.String(80),nullable=False),sa.Column('severity',sa.String(20),nullable=False),sa.Column('detail',sa.Text(),nullable=False),sa.Column('status',sa.String(30),nullable=False),sa.Column('created_at',sa.DateTime(),nullable=False))
    for name,col in [('entity','entity'),('record_ref','record_ref'),('issue_type','issue_type'),('status','status')]: op.create_index('ix_data_quality_issues_'+name,'data_quality_issues',[col])
    op.create_table('privacy_requests',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('requester',sa.String(120),nullable=False),sa.Column('request_type',sa.String(40),nullable=False),sa.Column('subject',sa.String(160),nullable=False),sa.Column('reason',sa.Text(),nullable=False),sa.Column('status',sa.String(30),nullable=False),sa.Column('approved_by',sa.String(120),nullable=True),sa.Column('created_at',sa.DateTime(),nullable=False),sa.Column('completed_at',sa.DateTime(),nullable=True))
    op.create_index('ix_privacy_requests_requester','privacy_requests',['requester']); op.create_index('ix_privacy_requests_status','privacy_requests',['status'])
def downgrade():
    op.drop_index('ix_privacy_requests_status',table_name='privacy_requests'); op.drop_index('ix_privacy_requests_requester',table_name='privacy_requests'); op.drop_table('privacy_requests')
    for n in ['status','issue_type','record_ref','entity']: op.drop_index('ix_data_quality_issues_'+n,table_name='data_quality_issues')
    op.drop_table('data_quality_issues'); op.drop_table('data_governance_policies')
