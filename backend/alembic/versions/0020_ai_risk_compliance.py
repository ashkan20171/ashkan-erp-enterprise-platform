"""enterprise ai risk and compliance center
Revision ID: 0020_ai_risk_compliance
Revises: 0019_ai_governance
"""
from alembic import op
import sqlalchemy as sa
revision='0020_ai_risk_compliance'; down_revision='0019_ai_governance'; branch_labels=None; depends_on=None

def upgrade():
    op.create_table('ai_model_registry',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('name',sa.String(160),nullable=False),sa.Column('provider',sa.String(120),nullable=False),sa.Column('model_name',sa.String(160),nullable=False),sa.Column('environment',sa.String(40),nullable=False,server_default='production'),sa.Column('data_classification',sa.String(80),nullable=False,server_default='internal'),sa.Column('enabled',sa.Boolean(),nullable=False,server_default=sa.true()),sa.Column('risk_score',sa.Float(),nullable=False,server_default='0'),sa.Column('created_at',sa.DateTime(),nullable=False))
    op.create_table('ai_risk_findings',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('title',sa.String(240),nullable=False),sa.Column('category',sa.String(80),nullable=False),sa.Column('severity',sa.String(30),nullable=False,server_default='medium'),sa.Column('status',sa.String(30),nullable=False,server_default='open'),sa.Column('score',sa.Float(),nullable=False,server_default='0'),sa.Column('details',sa.JSON(),nullable=False),sa.Column('created_at',sa.DateTime(),nullable=False))
    op.create_table('ai_evaluation_runs',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('model_id',sa.Integer(),nullable=True),sa.Column('accuracy_score',sa.Float(),nullable=False,server_default='0'),sa.Column('safety_score',sa.Float(),nullable=False,server_default='0'),sa.Column('explainability_score',sa.Float(),nullable=False,server_default='0'),sa.Column('drift_score',sa.Float(),nullable=False,server_default='0'),sa.Column('result',sa.JSON(),nullable=False),sa.Column('created_at',sa.DateTime(),nullable=False))

def downgrade():
    op.drop_table('ai_evaluation_runs'); op.drop_table('ai_risk_findings'); op.drop_table('ai_model_registry')
