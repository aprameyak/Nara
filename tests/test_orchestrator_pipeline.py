from unittest.mock import patch

from nara import orchestrator


def test_pipeline_runs_scan_plan_exploit_and_updates_session(tmp_path):
    fake_findings = [{"type": "CommandInjection", "file": "app.py", "line": 1}]
    fake_chain = [{"step": "Recon", "command": "curl http://localhost:8080"}]

    with patch("nara.orchestrator.scanner.run", return_value=fake_findings) as scan, \
         patch("nara.orchestrator.planner.run", return_value=fake_chain) as plan, \
         patch("nara.orchestrator.exploiter.run", return_value="done") as exploit:
        session = {"container_running": True}
        result = orchestrator._handle_pipeline(str(tmp_path), session)

    scan.assert_called_once()
    plan.assert_called_once_with(fake_findings, session)
    exploit.assert_called_once_with(fake_chain, session)
    assert session["findings"] == fake_findings
    assert session["kill_chain"] == fake_chain
    assert session["scan_path"] == str(tmp_path)
    assert "Pipeline complete" in result


def test_pipeline_aborts_when_scanner_finds_nothing(tmp_path):
    with patch("nara.orchestrator.scanner.run", return_value=[]), \
         patch("nara.orchestrator.planner.run") as plan, \
         patch("nara.orchestrator.exploiter.run") as exploit:
        result = orchestrator._handle_pipeline(str(tmp_path), {"container_running": True})

    plan.assert_not_called()
    exploit.assert_not_called()
    assert "aborted" in result.lower()


def test_pipeline_aborts_when_planner_returns_no_steps(tmp_path):
    with patch("nara.orchestrator.scanner.run", return_value=[{"type": "Other"}]), \
         patch("nara.orchestrator.planner.run", return_value=[]), \
         patch("nara.orchestrator.exploiter.run") as exploit:
        result = orchestrator._handle_pipeline(str(tmp_path), {"container_running": True})

    exploit.assert_not_called()
    assert "aborted" in result.lower()
