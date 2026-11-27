"""bpm optimization intelligence
Revision ID: 0015_bpm_optimization
Revises: 0014_bpm_intelligence_advanced
"""
from alembic import op
import sqlalchemy as sa
revision='0015_bpm_optimization'; down_revision='0014_bpm_intelligence_advanced'; branch_labels=None; depends_on=None

def upgrade():
    op.create_table('bpm_optimization_runs',
        sa.Column('id',sa.Integer(),primary_key=True), sa.Column('optimization_score',sa.Float(),nullable=False,server_default='100'),
        sa.Column('baseline',sa.JSON(),nullable=False), sa.Column('recommendations',sa.JSON(),nullable=False), sa.Column('created_at',sa.DateTime(),nullable=False))
    op.create_table('bpm_optimization_decisions',
        sa.Column('id',sa.Integer(),primary_key=True), sa.Column('run_id',sa.Integer(),nullable=False), sa.Column('title',sa.String(200),nullable=False),
        sa.Column('decision',sa.String(30),nullable=False,server_default='proposed'), sa.Column('owner',sa.String(120),nullable=True),
        sa.Column('notes',sa.Text(),nullable=True), sa.Column('created_at',sa.DateTime(),nullable=False))

def downgrade():
    op.drop_table('bpm_optimization_decisions'); op.drop_table('bpm_optimization_runs')
