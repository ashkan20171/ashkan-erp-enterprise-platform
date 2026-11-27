from alembic import op
import sqlalchemy as sa
revision='0036_dr_predictive_intelligence'
down_revision='0035_dr_validation_continuous'
branch_labels=None
depends_on=None
def upgrade():
    op.create_table('dr_risk_assessments',
        sa.Column('id',sa.Integer(),primary_key=True),
        sa.Column('readiness_score',sa.Float(),nullable=False),
        sa.Column('failure_probability',sa.Float(),nullable=False),
        sa.Column('rto_breach_probability',sa.Float(),nullable=False),
        sa.Column('rpo_breach_probability',sa.Float(),nullable=False),
        sa.Column('risk_level',sa.String(20),nullable=False),
        sa.Column('forecast_window_hours',sa.Integer(),nullable=False),
        sa.Column('findings',sa.JSON(),nullable=False),
        sa.Column('recommendations',sa.JSON(),nullable=False),
        sa.Column('service_priorities',sa.JSON(),nullable=False),
        sa.Column('metrics',sa.JSON(),nullable=False),
        sa.Column('created_at',sa.DateTime()))
def downgrade():
    op.drop_table('dr_risk_assessments')
