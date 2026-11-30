import os
os.environ.setdefault("DATABASE_URL", "sqlite:////tmp/cr02_01-savepoint-test.db")
os.environ.setdefault("AUTH_SECRET", "test-only-secret-that-is-long-enough-for-ci-123456")
from app import main


def test_governance_scan_rule_failure_isolated(monkeypatch):
    main.Base.metadata.create_all(main.engine)
    with main.SessionLocal() as db:
        db.query(main.GovernanceFinding).filter(main.GovernanceFinding.rule_code.like("CR0201-%")).delete(synchronize_session=False)
        db.query(main.GovernanceRuleCatalog).filter(main.GovernanceRuleCatalog.rule_code.like("CR0201-%")).delete(synchronize_session=False)
        db.commit()
        first=main.GovernanceRuleCatalog(rule_code="CR0201-fail",name="failure fixture",category="test",template_key="asset_required_field",enabled=True)
        second=main.GovernanceRuleCatalog(rule_code="CR0201-pass",name="success fixture",category="test",template_key="asset_required_field",enabled=True)
        db.add_all([first,second]);db.commit();db.refresh(first);db.refresh(second)
        user=type("UserFixture",(),{"username":"cr0201-test"})()
        def fake_executor(session,rule,tables):
            if rule.rule_code=="CR0201-fail":
                raise RuntimeError("simulated rule failure")
            return [("fixture.table","synthetic finding","fixture description",{"fixture":True})]
        monkeypatch.setattr(main,"_execute_governance_template",fake_executor)
        result=main.run_governance_scan({"scope":{},"rule_ids":[first.id,second.id]},user=user,db=db)
        assert result["status"]=="部分失败"
        assert result["errors"] and result["errors"][0]["rule_code"]=="CR0201-fail"
        assert result["issues_found"]==1
        persisted=db.scalar(main.select(main.GovernanceFinding).where(main.GovernanceFinding.rule_code=="CR0201-pass"))
        assert persisted is not None
        run=db.scalar(main.select(main.GovernanceScanRun).where(main.GovernanceScanRun.scan_code==result["scan_code"]))
        assert run is not None and run.status=="部分失败"
        db.delete(persisted);db.delete(run);db.delete(first);db.delete(second);db.commit()
