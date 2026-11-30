"""Persist governance rule configuration snapshots per scan run.
Revision ID: 0013_governance_rule_snapshots
Revises: 0012_governance_rule_catalog
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect

revision = "0013_governance_rule_snapshots"
down_revision = "0012_governance_rule_catalog"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    inspector = inspect(bind)
    if inspector.has_table("governance_scan_runs"):
        columns = {c["name"] for c in inspector.get_columns("governance_scan_runs")}
        if "rule_snapshot_json" not in columns:
            op.add_column("governance_scan_runs", sa.Column("rule_snapshot_json", sa.Text(), nullable=False, server_default="[]"))


def downgrade():
    bind = op.get_bind()
    inspector = inspect(bind)
    if inspector.has_table("governance_scan_runs"):
        columns = {c["name"] for c in inspector.get_columns("governance_scan_runs")}
        if "rule_snapshot_json" in columns:
            op.drop_column("governance_scan_runs", "rule_snapshot_json")
