"""event bus outbox and processed events"""
from alembic import op
import sqlalchemy as sa

revision='0007_event_bus_outbox'; down_revision='0006_enterprise_reliability'; branch_labels=None; depends_on=None

def upgrade():
    op.create_table('outbox_events',
        sa.Column('id',sa.Integer(),primary_key=True), sa.Column('event_id',sa.String(64),nullable=False), sa.Column('event_type',sa.String(160),nullable=False),
        sa.Column('aggregate_type',sa.String(100),nullable=False), sa.Column('aggregate_id',sa.String(100),nullable=False), sa.Column('payload',sa.Text(),nullable=False),
        sa.Column('status',sa.String(30),nullable=False,server_default='pending'), sa.Column('attempts',sa.Integer(),nullable=False,server_default='0'),
        sa.Column('published_at',sa.DateTime(timezone=True)), sa.Column('last_error',sa.Text()), sa.Column('created_at',sa.DateTime(timezone=True),nullable=False))
    op.create_index('ix_outbox_events_event_id','outbox_events',['event_id'],unique=True); op.create_index('ix_outbox_events_event_type','outbox_events',['event_type']); op.create_index('ix_outbox_events_status','outbox_events',['status']); op.create_index('ix_outbox_events_created_at','outbox_events',['created_at'])
    op.create_table('processed_events', sa.Column('id',sa.Integer(),primary_key=True), sa.Column('event_id',sa.String(64),nullable=False), sa.Column('consumer',sa.String(120),nullable=False), sa.Column('event_type',sa.String(160),nullable=False), sa.Column('processed_at',sa.DateTime(timezone=True),nullable=False))
    op.create_index('ix_processed_events_event_id','processed_events',['event_id'],unique=True); op.create_index('ix_processed_events_consumer','processed_events',['consumer']); op.create_index('ix_processed_events_event_type','processed_events',['event_type'])

def downgrade():
    op.drop_table('processed_events'); op.drop_table('outbox_events')
