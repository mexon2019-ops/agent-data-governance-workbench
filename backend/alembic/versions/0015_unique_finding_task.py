"""Enforce one governance task per finding.
Revision ID: 0015_unique_finding_task
Revises: 0014_finding_status_events
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect

revision = "0015_unique_finding_task"
down_revision = "0014_finding_status_events"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    inspector = inspect(bind)
    if inspector.has_table("governance_tasks"):
        cols = {c["name"] for c in inspector.get_columns("governance_tasks")}
        if "originating_finding_id" not in cols:
            op.add_column("governance_tasks", sa.Column("originating_finding_id", sa.Integer(), sa.ForeignKey("governance_findings.id", ondelete="SET NULL"), nullable=True))
            # SQLite and common production engines support FK constraints via
            # table rebuild or dialect-specific handling; create the unique index
            # here and use ORM's FK declaration for fresh schemas.
        indexes = {i["name"] for i in inspector.get_indexes("governance_tasks")}
        if "uq_governance_task_originating_finding" not in indexes:
            op.create_index("uq_governance_task_originating_finding", "governance_tasks", ["originating_finding_id"], unique=True)


def downgrade():
    bind = op.get_bind()
    inspector = inspect(bind)
    if inspector.has_table("governance_tasks"):
        indexes = {i["name"] for i in inspector.get_indexes("governance_tasks")}
        if "uq_governance_task_originating_finding" in indexes:
            op.drop_index("uq_governance_task_originating_finding", table_name="governance_tasks")
        cols = {c["name"] for c in inspector.get_columns("governance_tasks")}
        if "originating_finding_id" in cols:
            op.drop_column("governance_tasks", "originating_finding_id")
