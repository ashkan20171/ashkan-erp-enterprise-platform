"""governance compliance controls
Revision ID: 0003_governance_compliance
Revises: 0002_enterprise_iam
"""
from alembic import op
import sqlalchemy as sa
revision='0003_governance_compliance'; down_revision='0002_enterprise_iam'; branch_labels=None; depends_on=None

def upgrade():
    op.create_table('governance_controls',
        sa.Column('id',sa.Integer(),primary_key=True),sa.Column('code',sa.String(80),nullable=False),
        sa.Column('name',sa.String(180),nullable=False),sa.Column('category',sa.String(80),nullable=False),
        sa.Column('description',sa.Text(),nullable=False),sa.Column('enabled',sa.Boolean(),nullable=False),
        sa.Column('severity',sa.String(20),nullable=False),sa.Column('created_at',sa.DateTime(),nullable=False))
    op.create_index('ix_governance_controls_code','governance_controls',['code'],unique=True)
    op.create_table('compliance_exceptions',
        sa.Column('id',sa.Integer(),primary_key=True),sa.Column('control_code',sa.String(80),nullable=False),
        sa.Column('subject',sa.String(160),nullable=False),sa.Column('reason',sa.Text(),nullable=False),
        sa.Column('owner',sa.String(80),nullable=False),sa.Column('status',sa.String(30),nullable=False),
        sa.Column('expires_at',sa.DateTime(),nullable=True),sa.Column('approved_by',sa.String(80),nullable=True),
        sa.Column('created_at',sa.DateTime(),nullable=False))
    op.create_index('ix_compliance_exceptions_control_code','compliance_exceptions',['control_code'])

def downgrade():
    op.drop_index('ix_compliance_exceptions_control_code',table_name='compliance_exceptions'); op.drop_table('compliance_exceptions')
    op.drop_index('ix_governance_controls_code',table_name='governance_controls'); op.drop_table('governance_controls')
