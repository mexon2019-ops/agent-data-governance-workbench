import os
os.environ.setdefault("DATABASE_URL", "sqlite:////tmp/cr02_03-status-history-test.db")
os.environ.setdefault("AUTH_SECRET", "test-only-secret-that-is-long-enough-for-ci-123456")
from app import main


def test_status_change_persists_history_and_note():
    main.Base.metadata.create_all(main.engine)
    with main.SessionLocal() as db:
        finding = main.GovernanceFinding(
            fingerprint="cr0203-status-history-fingerprint",
            source_type="test", source_ref="fixture", rule_code="CR0203",
            title="status history fixture", description="fixture", severity="中",
            status="待处理", evidence_json="{}",
        )
        db.add(finding); db.commit(); db.refresh(finding)
        user = type("UserFixture", (), {"username": "cr0203-actor"})()
        result = main.update_finding_status(
            finding.id, main.FindingStatusIn(status="处理中", note="开始整改"),
            user=user, db=db,
        )
        assert result["status"] == "处理中"
        events = db.scalars(main.select(main.GovernanceFindingStatusEvent).where(main.GovernanceFindingStatusEvent.finding_id == finding.id)).all()
        assert len(events) == 1
        event = events[0]
        assert event.from_status == "待处理"
        assert event.to_status == "处理中"
        assert event.actor == "cr0203-actor"
        assert event.note == "开始整改"
        history = main.finding_status_history(finding.id, _user=user, db=db)
        assert history["total"] == 1
        assert history["items"][0]["note"] == "开始整改"
        # A repeated status is a no-op for transition history.
        main.update_finding_status(finding.id, main.FindingStatusIn(status="处理中", note="无变化"), user=user, db=db)
        assert db.query(main.GovernanceFindingStatusEvent).filter_by(finding_id=finding.id).count() == 1
        db.delete(finding); db.commit()
