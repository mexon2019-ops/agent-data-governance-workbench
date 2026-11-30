import os
os.environ.setdefault("DATABASE_URL", "sqlite:////tmp/cr0205-finding-registration-test.db")
os.environ.setdefault("AUTH_SECRET", "test-only-secret-that-is-long-enough-for-ci-123456")
from app import main


def test_registration_recovers_from_fingerprint_insert_collision(monkeypatch):
    main.Base.metadata.create_all(main.engine)
    payload = main.FindingIn(
        source_type="test", source_ref="fixture", rule_code="CR0205",
        title="concurrent registration", description="new description", severity="高",
        evidence={"fixture": True},
    )
    canonical = main.json.dumps({
        "source_type": payload.source_type.strip(),
        "source_ref": payload.source_ref.strip(),
        "rule_code": payload.rule_code.strip(),
        "title": payload.title.strip(),
    }, sort_keys=True, separators=(",", ":"))
    fingerprint = main.hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    with main.SessionLocal() as db:
        existing = main.GovernanceFinding(
            fingerprint=fingerprint, source_type="test", source_ref="fixture",
            rule_code="CR0205", title="concurrent registration",
            description="seed", severity="中", evidence_json="{}",
        )
        db.add(existing); db.commit()
        original_scalar = db.scalar
        first_lookup = {"pending": True}
        def collision_scalar(statement, *args, **kwargs):
            if first_lookup["pending"]:
                first_lookup["pending"] = False
                return None
            return original_scalar(statement, *args, **kwargs)
        monkeypatch.setattr(db, "scalar", collision_scalar)
        user = type("UserFixture", (), {"username": "cr0205-test"})()
        result = main.register_governance_finding(payload, user=user, db=db)
        assert result["created"] is False
        assert result["fingerprint"] == fingerprint
        persisted = original_scalar(main.select(main.GovernanceFinding).where(main.GovernanceFinding.fingerprint == fingerprint))
        assert persisted is not None
        assert persisted.description == "seed"
        recovered_audit = original_scalar(main.select(main.AuditLog).where(main.AuditLog.resource == f"governance_finding:{fingerprint}:registration_collision_recovered"))
        assert recovered_audit is not None
        assert recovered_audit.actor == "cr0205-test"
