"""process mining and digital twin
Revision ID: 0016_process_intelligence
Revises: 0015_bpm_optimization
"""
from alembic import op
import sqlalchemy as sa
revision='0016_process_intelligence'; down_revision='0015_bpm_optimization'; branch_labels=None; depends_on=None

def upgrade():
    op.create_table('process_mining_snapshots',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('process_id',sa.Integer(),nullable=True),sa.Column('conformance_score',sa.Float(),nullable=False,server_default='100'),sa.Column('cycle_time_minutes',sa.Float(),nullable=False,server_default='0'),sa.Column('variants',sa.JSON(),nullable=False),sa.Column('bottlenecks',sa.JSON(),nullable=False),sa.Column('anomalies',sa.JSON(),nullable=False),sa.Column('created_at',sa.DateTime(),nullable=False))
    op.create_table('digital_twin_scenarios',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('name',sa.String(160),nullable=False),sa.Column('input_data',sa.JSON(),nullable=False),sa.Column('result',sa.JSON(),nullable=False),sa.Column('created_at',sa.DateTime(),nullable=False))

def downgrade():
    op.drop_table('digital_twin_scenarios'); op.drop_table('process_mining_snapshots')
