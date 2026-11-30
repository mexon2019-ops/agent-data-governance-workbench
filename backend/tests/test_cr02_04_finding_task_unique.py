import os
os.environ.setdefault("DATABASE_URL", "sqlite:////tmp/cr02_04-finding-task-test.db")
os.environ.setdefault("AUTH_SECRET", "test-only-secret-that-is-long-enough-for-ci-123456")
from app import main


def test_finding_task_link_is_unique_and_repeat_request_conflicts():
    main.Base.metadata.create_all(main.engine)
    with main.SessionLocal() as db:
        finding=main.GovernanceFinding(
            fingerprint="cr0204-task-link-fingerprint",source_type="test",source_ref="fixture",
            rule_code="CR0204",title="task-link fixture",description="fixture",severity="中",
            status="待处理",evidence_json="{}",
        )
        db.add(finding);db.commit();db.refresh(finding)
        user=type("UserFixture",(),{"username":"cr0204-actor"})()
        result=main.finding_create_task(finding.id,user=user,db=db)
        assert result["finding_id"]==finding.id
        assert finding.task_id==result["task_id"]
        task=db.get(main.GovernanceTask,result["task_id"])
        assert task.originating_finding_id==finding.id
        try:
            main.finding_create_task(finding.id,user=user,db=db)
            assert False, "second task creation must be rejected"
        except main.HTTPException as exc:
            assert exc.status_code==409
        assert db.query(main.GovernanceTask).filter_by(originating_finding_id=finding.id).count()==1
        db.delete(finding);db.commit()
