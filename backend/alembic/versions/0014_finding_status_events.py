"""Persist finding status transition history.
Revision ID: 0014_finding_status_events
Revises: 0013_governance_rule_snapshots
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect

revision = "0014_finding_status_events"
down_revision = "0013_governance_rule_snapshots"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    inspector = inspect(bind)
    if not inspector.has_table("governance_finding_status_events"):
        op.create_table(
            "governance_finding_status_events",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("finding_id", sa.Integer(), sa.ForeignKey("governance_findings.id", ondelete="CASCADE"), nullable=False),
            sa.Column("from_status", sa.String(length=30), nullable=False),
            sa.Column("to_status", sa.String(length=30), nullable=False),
            sa.Column("actor", sa.String(length=120), nullable=False, server_default=""),
            sa.Column("note", sa.Text(), nullable=False, server_default=""),
            sa.Column("created_at", sa.DateTime(), nullable=False),
        )
        op.create_index("ix_governance_finding_status_events_finding_id", "governance_finding_status_events", ["finding_id"])
        op.create_index("ix_governance_finding_status_events_created_at", "governance_finding_status_events", ["created_at"])


def downgrade():
    bind = op.get_bind()
    inspector = inspect(bind)
    if inspector.has_table("governance_finding_status_events"):
        indexes = {idx["name"] for idx in inspector.get_indexes("governance_finding_status_events")}
        if "ix_governance_finding_status_events_created_at" in indexes:
            op.drop_index("ix_governance_finding_status_events_created_at", table_name="governance_finding_status_events")
        if "ix_governance_finding_status_events_finding_id" in indexes:
            op.drop_index("ix_governance_finding_status_events_finding_id", table_name="governance_finding_status_events")
        op.drop_table("governance_finding_status_events")
