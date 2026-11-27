"""immutable audit chain and threat intelligence
Revision ID: 0004_audit_threat_intelligence
Revises: 0003_governance_compliance
"""
from alembic import op
import sqlalchemy as sa
revision='0004_audit_threat_intelligence'; down_revision='0003_governance_compliance'; branch_labels=None; depends_on=None

def upgrade():
    op.add_column('audit_logs', sa.Column('prev_hash', sa.String(64), nullable=True))
    op.add_column('audit_logs', sa.Column('record_hash', sa.String(64), nullable=True))
    op.create_index('ix_audit_logs_prev_hash','audit_logs',['prev_hash'])
    op.create_unique_constraint('uq_audit_logs_record_hash','audit_logs',['record_hash'])
    op.create_table('threat_signals',
        sa.Column('id',sa.Integer(),primary_key=True), sa.Column('actor',sa.String(120),nullable=False),
        sa.Column('source',sa.String(120),nullable=False), sa.Column('risk_score',sa.Integer(),nullable=False),
        sa.Column('severity',sa.String(20),nullable=False), sa.Column('signal_type',sa.String(100),nullable=False),
        sa.Column('detail',sa.Text(),nullable=False), sa.Column('status',sa.String(30),nullable=False),
        sa.Column('created_at',sa.DateTime(),nullable=False))
    op.create_index('ix_threat_signals_actor','threat_signals',['actor'])
    op.create_index('ix_threat_signals_risk_score','threat_signals',['risk_score'])
    op.create_index('ix_threat_signals_signal_type','threat_signals',['signal_type'])
    op.create_index('ix_threat_signals_status','threat_signals',['status'])
    op.create_index('ix_threat_signals_created_at','threat_signals',['created_at'])

def downgrade():
    op.drop_index('ix_threat_signals_created_at',table_name='threat_signals'); op.drop_index('ix_threat_signals_status',table_name='threat_signals'); op.drop_index('ix_threat_signals_signal_type',table_name='threat_signals'); op.drop_index('ix_threat_signals_risk_score',table_name='threat_signals'); op.drop_index('ix_threat_signals_actor',table_name='threat_signals'); op.drop_table('threat_signals')
    op.drop_constraint('uq_audit_logs_record_hash','audit_logs',type_='unique'); op.drop_index('ix_audit_logs_prev_hash',table_name='audit_logs')
    op.drop_column('audit_logs','record_hash'); op.drop_column('audit_logs','prev_hash')
