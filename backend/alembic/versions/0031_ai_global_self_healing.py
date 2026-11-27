from alembic import op
import sqlalchemy as sa
revision='0031_ai_global_self_healing'; down_revision='0030_ai_autonomous_traffic'; branch_labels=None; depends_on=None
def upgrade():
    op.create_table('ai_self_healing_policies',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('name',sa.String(140),nullable=False),sa.Column('enabled',sa.Boolean(),nullable=False),sa.Column('error_threshold',sa.Float(),nullable=False),sa.Column('latency_threshold_ms',sa.Float(),nullable=False),sa.Column('recovery_error_threshold',sa.Float(),nullable=False),sa.Column('cooldown_minutes',sa.Integer(),nullable=False),sa.Column('require_approval',sa.Boolean(),nullable=False),sa.Column('created_at',sa.DateTime()))
    op.create_table('ai_self_healing_incidents',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('policy_id',sa.Integer(),nullable=True),sa.Column('region_id',sa.Integer(),nullable=False),sa.Column('failover_region_id',sa.Integer(),nullable=True),sa.Column('severity',sa.String(20),nullable=False),sa.Column('status',sa.String(24),nullable=False),sa.Column('trigger',sa.String(80),nullable=False),sa.Column('detail',sa.String(700),nullable=False),sa.Column('before_state',sa.JSON()),sa.Column('after_state',sa.JSON()),sa.Column('metrics',sa.JSON()),sa.Column('detected_at',sa.DateTime()),sa.Column('resolved_at',sa.DateTime()))
def downgrade():
    op.drop_table('ai_self_healing_incidents'); op.drop_table('ai_self_healing_policies')
