import os
os.environ.setdefault("DATABASE_URL", "sqlite:////tmp/cr0208-scope-validation-test.db")
os.environ.setdefault("AUTH_SECRET", "test-only-secret-that-is-long-enough-for-ci-123456")
from fastapi import HTTPException
from app import main


def test_scope_rejects_boolean_source_id():
    try:
        main._validate_governance_scan_scope({"source_id": True})
    except HTTPException as exc:
        assert exc.status_code == 422
    else:
        raise AssertionError("bool source_id must be rejected")


def test_scope_rejects_unknown_keys():
    try:
        main._validate_governance_scan_scope({"source_id": 1, "all": True})
    except HTTPException as exc:
        assert exc.status_code == 422
    else:
        raise AssertionError("unexpected scope key must be rejected")


def test_scope_rejects_boolean_and_duplicate_table_ids():
    for scope in ({"table_ids": [True]}, {"table_ids": [1, 1]}):
        try:
            main._validate_governance_scan_scope(scope)
        except HTTPException as exc:
            assert exc.status_code == 422
        else:
            raise AssertionError(f"invalid scope accepted: {scope}")


def test_scope_accepts_intersection_scope():
    assert main._validate_governance_scan_scope({"source_id": 3, "table_ids": [4, 5]}) == (3, [4, 5])
    assert main._validate_governance_scan_scope({}) == (None, None)
