"""accounting core
Revision ID: 0001_accounting_core
Revises:
"""
from alembic import op
import sqlalchemy as sa
revision='0001_accounting_core'; down_revision=None; branch_labels=None; depends_on=None
def upgrade():
    op.create_table('fiscal_periods',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('code',sa.String(30),unique=True),sa.Column('name',sa.String(120),nullable=False),sa.Column('start_date',sa.String(10),nullable=False),sa.Column('end_date',sa.String(10),nullable=False),sa.Column('status',sa.String(20),nullable=False),sa.Column('created_at',sa.DateTime(timezone=True)))
    op.create_table('chart_accounts',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('code',sa.String(30),unique=True),sa.Column('name',sa.String(160),nullable=False),sa.Column('account_type',sa.String(30),nullable=False),sa.Column('parent_code',sa.String(30)),sa.Column('normal_balance',sa.String(10),nullable=False),sa.Column('active',sa.Boolean(),nullable=False))
    op.create_table('accounting_journals',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('journal_no',sa.String(40),unique=True),sa.Column('period_id',sa.Integer(),sa.ForeignKey('fiscal_periods.id'),nullable=False),sa.Column('entry_date',sa.String(10),nullable=False),sa.Column('description',sa.Text(),nullable=False),sa.Column('reference_type',sa.String(50)),sa.Column('reference_id',sa.String(80)),sa.Column('status',sa.String(20),nullable=False),sa.Column('created_by',sa.String(100),nullable=False),sa.Column('posted_by',sa.String(100)),sa.Column('posted_at',sa.DateTime(timezone=True)),sa.Column('created_at',sa.DateTime(timezone=True)))
    op.create_table('accounting_journal_lines',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('journal_id',sa.Integer(),sa.ForeignKey('accounting_journals.id'),nullable=False),sa.Column('account_code',sa.String(30),nullable=False),sa.Column('description',sa.Text()),sa.Column('debit',sa.Numeric(18,2),nullable=False),sa.Column('credit',sa.Numeric(18,2),nullable=False),sa.Column('line_no',sa.Integer(),nullable=False))
def downgrade():
    op.drop_table('accounting_journal_lines'); op.drop_table('accounting_journals'); op.drop_table('chart_accounts'); op.drop_table('fiscal_periods')
