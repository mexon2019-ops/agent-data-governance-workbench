"""Governance rule catalog.
Revision ID: 0012_governance_rule_catalog
Revises: 0011_unified_governance_findings
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect

revision = "0012_governance_rule_catalog"
down_revision = "0011_unified_governance_findings"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    inspector = inspect(bind)
    if not inspector.has_table("governance_rule_catalog"):
        op.create_table(
            "governance_rule_catalog",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("rule_code", sa.String(100), nullable=False),
            sa.Column("name", sa.String(180), nullable=False),
            sa.Column("category", sa.String(40), nullable=False),
            sa.Column("template_key", sa.String(80), nullable=False),
            sa.Column("description", sa.Text(), nullable=False, server_default=""),
            sa.Column("severity", sa.String(20), nullable=False, server_default="中"),
            sa.Column("config_json", sa.Text(), nullable=False, server_default="{}"),
            sa.Column("version", sa.Integer(), nullable=False, server_default="1"),
            sa.Column("enabled", sa.Boolean(), nullable=False, server_default="1"),
            sa.Column("created_by", sa.String(120), nullable=False, server_default=""),
            sa.Column("updated_at", sa.DateTime(), nullable=False),
        )

    existing_indexes = {item["name"] for item in inspect(bind).get_indexes("governance_rule_catalog")}
    for name, column, unique in [
        ("ix_governance_rule_catalog_rule_code", "rule_code", True),
        ("ix_governance_rule_catalog_category", "category", False),
        ("ix_governance_rule_catalog_enabled", "enabled", False),
    ]:
        if name not in existing_indexes:
            op.create_index(name, "governance_rule_catalog", [column], unique=unique)


def downgrade():
    bind = op.get_bind()
    inspector = inspect(bind)
    if inspector.has_table("governance_rule_catalog"):
        existing_indexes = {item["name"] for item in inspector.get_indexes("governance_rule_catalog")}
        for name in [
            "ix_governance_rule_catalog_enabled",
            "ix_governance_rule_catalog_category",
            "ix_governance_rule_catalog_rule_code",
        ]:
            if name in existing_indexes:
                op.drop_index(name, table_name="governance_rule_catalog")
        op.drop_table("governance_rule_catalog")
