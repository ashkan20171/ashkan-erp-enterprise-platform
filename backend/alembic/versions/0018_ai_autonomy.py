from alembic import op
import sqlalchemy as sa
revision='0018_ai_autonomy'; down_revision='0017_ai_operations'; branch_labels=None; depends_on=None
def upgrade():
    op.create_table('ai_autonomy_policies',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('name',sa.String(160),nullable=False),sa.Column('action_type',sa.String(120),nullable=False),sa.Column('max_risk_score',sa.Float(),server_default='30'),sa.Column('min_confidence',sa.Float(),server_default='75'),sa.Column('require_human',sa.Boolean(),server_default=sa.true()),sa.Column('enabled',sa.Boolean(),server_default=sa.true()),sa.Column('created_at',sa.DateTime(),server_default=sa.func.now()))
    op.create_table('ai_autonomy_actions',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('decision_id',sa.Integer()),sa.Column('action_type',sa.String(120),nullable=False),sa.Column('status',sa.String(40),server_default='simulated'),sa.Column('risk_score',sa.Float(),server_default='0'),sa.Column('confidence',sa.Float(),server_default='0'),sa.Column('guardrail_result',sa.JSON(),nullable=False),sa.Column('result',sa.JSON()),sa.Column('created_at',sa.DateTime(),server_default=sa.func.now()))
    op.bulk_insert(sa.table('ai_autonomy_policies',sa.column('name',sa.String),sa.column('action_type',sa.String),sa.column('max_risk_score',sa.Float),sa.column('min_confidence',sa.Float),sa.column('require_human',sa.Boolean),sa.column('enabled',sa.Boolean)),[
      {'name':'Low Risk Monitor','action_type':'monitor','max_risk_score':30,'min_confidence':70,'require_human':False,'enabled':True},
      {'name':'Controlled Process Action','action_type':'*','max_risk_score':35,'min_confidence':80,'require_human':True,'enabled':True}])
def downgrade():
    op.drop_table('ai_autonomy_actions'); op.drop_table('ai_autonomy_policies')
