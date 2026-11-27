"""enterprise IAM and security controls
Revision ID: 0002_enterprise_iam
Revises: 0001_accounting_core
"""
from alembic import op
import sqlalchemy as sa
revision='0002_enterprise_iam'; down_revision='0001_accounting_core'; branch_labels=None; depends_on=None

def upgrade():
    with op.batch_alter_table('users') as b:
        b.add_column(sa.Column('mfa_secret',sa.String(255),nullable=True))
        b.add_column(sa.Column('password_changed_at',sa.DateTime(),nullable=True))
        b.add_column(sa.Column('password_expires_at',sa.DateTime(),nullable=True))
        b.add_column(sa.Column('risk_score',sa.Integer(),nullable=False,server_default='0'))
    with op.batch_alter_table('security_policy') as b:
        b.add_column(sa.Column('password_expiry_days',sa.Integer(),nullable=False,server_default='90'))
        b.add_column(sa.Column('max_active_sessions',sa.Integer(),nullable=False,server_default='5'))
        b.add_column(sa.Column('risk_threshold',sa.Integer(),nullable=False,server_default='70'))
    op.create_table('user_sessions',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('user_id',sa.Integer(),sa.ForeignKey('users.id'),nullable=False),sa.Column('refresh_token_hash',sa.String(128),unique=True,nullable=False),sa.Column('device_name',sa.String(160),nullable=False),sa.Column('user_agent',sa.Text(),nullable=False),sa.Column('ip_address',sa.String(64),nullable=False),sa.Column('created_at',sa.DateTime(),nullable=False),sa.Column('last_seen_at',sa.DateTime(),nullable=False),sa.Column('expires_at',sa.DateTime(),nullable=False),sa.Column('revoked_at',sa.DateTime()),sa.Column('active',sa.Boolean(),nullable=False))
    op.create_index('ix_user_sessions_user_id','user_sessions',['user_id'])
    op.create_table('password_history',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('user_id',sa.Integer(),sa.ForeignKey('users.id'),nullable=False),sa.Column('password_hash',sa.String(255),nullable=False),sa.Column('created_at',sa.DateTime(),nullable=False))
    op.create_index('ix_password_history_user_id','password_history',['user_id'])
    op.create_table('mfa_recovery_codes',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('user_id',sa.Integer(),sa.ForeignKey('users.id'),nullable=False),sa.Column('code_hash',sa.String(255),nullable=False),sa.Column('used_at',sa.DateTime()),sa.Column('created_at',sa.DateTime(),nullable=False))
    op.create_index('ix_mfa_recovery_codes_user_id','mfa_recovery_codes',['user_id'])

def downgrade():
    op.drop_index('ix_mfa_recovery_codes_user_id',table_name='mfa_recovery_codes'); op.drop_table('mfa_recovery_codes')
    op.drop_index('ix_password_history_user_id',table_name='password_history'); op.drop_table('password_history')
    op.drop_index('ix_user_sessions_user_id',table_name='user_sessions'); op.drop_table('user_sessions')
    with op.batch_alter_table('security_policy') as b:
        b.drop_column('risk_threshold'); b.drop_column('max_active_sessions'); b.drop_column('password_expiry_days')
    with op.batch_alter_table('users') as b:
        b.drop_column('risk_score'); b.drop_column('password_expires_at'); b.drop_column('password_changed_at'); b.drop_column('mfa_secret')
