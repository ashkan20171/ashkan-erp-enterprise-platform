from alembic import op
import sqlalchemy as sa
revision='0017_ai_operations'; down_revision='0016_process_intelligence'; branch_labels=None; depends_on=None
def upgrade():
    op.create_table('ai_decisions',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('decision_type',sa.String(60),nullable=False),sa.Column('context',sa.JSON(),nullable=False),sa.Column('recommendation',sa.JSON(),nullable=False),sa.Column('action',sa.String(120)),sa.Column('confidence',sa.Float(),server_default='0'),sa.Column('risk_score',sa.Float(),server_default='0'),sa.Column('human_required',sa.Boolean(),server_default=sa.true()),sa.Column('status',sa.String(30),server_default='proposed'),sa.Column('override_by',sa.String(120)),sa.Column('result',sa.JSON()),sa.Column('created_at',sa.DateTime(),server_default=sa.func.now()))
    op.create_table('ai_guardrails',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('name',sa.String(160),nullable=False),sa.Column('action_type',sa.String(120),nullable=False),sa.Column('max_risk_score',sa.Float(),server_default='30'),sa.Column('requires_human',sa.Boolean(),server_default=sa.true()),sa.Column('enabled',sa.Boolean(),server_default=sa.true()),sa.Column('created_at',sa.DateTime(),server_default=sa.func.now()))
def downgrade():
    op.drop_table('ai_guardrails'); op.drop_table('ai_decisions')
