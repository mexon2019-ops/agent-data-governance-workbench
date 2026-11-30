import os
from types import SimpleNamespace

os.environ.setdefault("DATABASE_URL", "sqlite:////tmp/cr0207-source-identity-test.db")
os.environ.setdefault("AUTH_SECRET", "test-only-secret-that-is-long-enough-for-ci-123456")
from app import main


def test_metadata_finding_reference_is_source_qualified():
    table_a = SimpleNamespace(source_id=11, schema_name="dbo", table_name="orders")
    table_b = SimpleNamespace(source_id=12, schema_name="dbo", table_name="orders")
    ref_a = main._governance_table_ref(table_a)
    ref_b = main._governance_table_ref(table_b)
    assert ref_a == "source:11:dbo.orders"
    assert ref_b == "source:12:dbo.orders"
    assert ref_a != ref_b
