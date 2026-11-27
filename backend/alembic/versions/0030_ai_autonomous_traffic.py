from alembic import op
import sqlalchemy as sa
revision='0030_ai_autonomous_traffic'; down_revision='0029_ai_edge_optimization'; branch_labels=None; depends_on=None
def upgrade():
    op.create_table('ai_autonomous_traffic_policies',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('name',sa.String(140),nullable=False),sa.Column('enabled',sa.Boolean(),nullable=False),sa.Column('autonomy_mode',sa.String(24),nullable=False),sa.Column('min_confidence',sa.Float(),nullable=False),sa.Column('max_risk',sa.String(20),nullable=False),sa.Column('cooldown_minutes',sa.Integer(),nullable=False),sa.Column('max_weight_change',sa.Float(),nullable=False),sa.Column('rollback_error_threshold',sa.Float(),nullable=False),sa.Column('created_at',sa.DateTime()))
    op.create_table('ai_autonomous_traffic_actions',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('policy_id',sa.Integer(),nullable=True),sa.Column('action',sa.String(40),nullable=False),sa.Column('status',sa.String(24),nullable=False),sa.Column('from_region_id',sa.Integer(),nullable=True),sa.Column('to_region_id',sa.Integer(),nullable=True),sa.Column('confidence',sa.Float(),nullable=False),sa.Column('risk',sa.String(20),nullable=False),sa.Column('reason',sa.String(700),nullable=False),sa.Column('before_state',sa.JSON()),sa.Column('after_state',sa.JSON()),sa.Column('metrics',sa.JSON()),sa.Column('created_at',sa.DateTime()),sa.Column('completed_at',sa.DateTime()))
def downgrade():
    op.drop_table('ai_autonomous_traffic_actions'); op.drop_table('ai_autonomous_traffic_policies')
