import os
os.environ.setdefault("DATABASE_URL", "sqlite:////tmp/cr02_02-snapshot-test.db")
os.environ.setdefault("AUTH_SECRET", "test-only-secret-that-is-long-enough-for-ci-123456")
from app import main


def test_scan_run_persists_rule_configuration_snapshot(monkeypatch):
    main.Base.metadata.create_all(main.engine)
    with main.SessionLocal() as db:
        rule=main.GovernanceRuleCatalog(rule_code="CR0202-snapshot",name="snapshot fixture",category="test",template_key="asset_required_field",description="fixture",severity="高",config_json='{"required":["owner"]}',version=7,enabled=True)
        db.add(rule);db.commit();db.refresh(rule)
        user=type("UserFixture",(),{"username":"cr0202-test"})()
        monkeypatch.setattr(main,"_execute_governance_template",lambda session,rule,tables: [])
        result=main.run_governance_scan({"scope":{},"rule_ids":[rule.id]},user=user,db=db)
        scan=db.scalar(main.select(main.GovernanceScanRun).where(main.GovernanceScanRun.scan_code==result["scan_code"]))
        snapshot=main.json.loads(scan.rule_snapshot_json)
        assert snapshot==[{"rule_code":"CR0202-snapshot","version":7,"name":"snapshot fixture","category":"test","template_key":"asset_required_field","description":"fixture","severity":"高","config":{"required":["owner"]},"enabled":True}]
        db.delete(scan);db.delete(rule);db.commit()
