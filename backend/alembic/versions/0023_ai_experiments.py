"""enterprise ai experiment and model serving platform
Revision ID: 0023_ai_experiments
Revises: 0022_ai_mlops
"""
from alembic import op
import sqlalchemy as sa
revision='0023_ai_experiments'; down_revision='0022_ai_mlops'; branch_labels=None; depends_on=None

def upgrade():
    op.create_table('ai_experiments',
      sa.Column('id',sa.Integer(),primary_key=True),sa.Column('name',sa.String(160),nullable=False),sa.Column('model_id',sa.Integer(),nullable=True),sa.Column('champion_version_id',sa.Integer(),nullable=True),sa.Column('challenger_version_id',sa.Integer(),nullable=True),sa.Column('status',sa.String(40),nullable=False,server_default='draft'),sa.Column('traffic_percent',sa.Float(),nullable=False,server_default='10'),sa.Column('auto_rollback',sa.Boolean(),nullable=False,server_default=sa.true()),sa.Column('created_at',sa.DateTime(),nullable=False))
    op.create_table('ai_experiment_runs',
      sa.Column('id',sa.Integer(),primary_key=True),sa.Column('experiment_id',sa.Integer(),nullable=False),sa.Column('champion_score',sa.Float(),nullable=False,server_default='0'),sa.Column('challenger_score',sa.Float(),nullable=False,server_default='0'),sa.Column('champion_latency_ms',sa.Float(),nullable=False,server_default='0'),sa.Column('challenger_latency_ms',sa.Float(),nullable=False,server_default='0'),sa.Column('decision',sa.String(40),nullable=False,server_default='monitor'),sa.Column('metrics',sa.JSON(),nullable=False),sa.Column('created_at',sa.DateTime(),nullable=False))

def downgrade():
    op.drop_table('ai_experiment_runs'); op.drop_table('ai_experiments')
