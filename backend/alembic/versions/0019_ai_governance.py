"""ai governance and explainability

Revision ID: 0019_ai_governance
Revises: 0018_ai_autonomy
"""
from alembic import op
import sqlalchemy as sa

revision='0019_ai_governance'
down_revision='0018_ai_autonomy'
branch_labels=None
depends_on=None

def upgrade():
    op.create_table('ai_governance_policies',
        sa.Column('id',sa.Integer(),primary_key=True),
        sa.Column('name',sa.String(160),nullable=False),
        sa.Column('action_type',sa.String(120),nullable=False),
        sa.Column('max_risk_score',sa.Float(),nullable=False,server_default='40'),
        sa.Column('min_confidence',sa.Float(),nullable=False,server_default='70'),
        sa.Column('explainability_required',sa.Boolean(),nullable=False,server_default=sa.true()),
        sa.Column('human_approval_required',sa.Boolean(),nullable=False,server_default=sa.true()),
        sa.Column('enabled',sa.Boolean(),nullable=False,server_default=sa.true()),
        sa.Column('created_at',sa.DateTime(),nullable=False),
    )
    op.create_table('ai_decision_reviews',
        sa.Column('id',sa.Integer(),primary_key=True),
        sa.Column('action_type',sa.String(120),nullable=False),
        sa.Column('decision',sa.String(40),nullable=False),
        sa.Column('risk_score',sa.Float(),nullable=False,server_default='0'),
        sa.Column('confidence',sa.Float(),nullable=False,server_default='0'),
        sa.Column('explanation',sa.JSON(),nullable=False),
        sa.Column('feedback',sa.JSON(),nullable=True),
        sa.Column('reviewer',sa.String(160),nullable=True),
        sa.Column('created_at',sa.DateTime(),nullable=False),
    )

def downgrade():
    op.drop_table('ai_decision_reviews')
    op.drop_table('ai_governance_policies')
