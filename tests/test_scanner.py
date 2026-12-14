import json
from pathlib import Path

from nara.agents.scanner import (
    _dedupe_by_location,
    _merge_findings,
    _merge_two_findings,
    _normalize_finding,
    _parse_bandit_fallback,
    _relativize_finding_paths,
)

FIXTURES = Path(__file__).parent / "fixtures"


def test_normalize_finding_maps_alt_keys():
    f = _normalize_finding({"vuln_type": "CommandInjection", "path": "app.py", "lineno": "12", "risk": "high", "issue_text": "bad"})
    assert f == {
        "type": "CommandInjection",
        "file": "app.py",
        "line": 12,
        "severity": "high",
        "description": "bad",
        "exploitability": "",
    }


def test_normalize_finding_fills_defaults():
    f = _normalize_finding({})
    assert f["type"] == "Other"
    assert f["file"] == "unknown"
    assert f["line"] == 0
    assert f["severity"] == "medium"


def test_normalize_finding_coerces_bad_line_to_zero():
    f = _normalize_finding({"line": "not-a-number"})
    assert f["line"] == 0


def test_relativize_finding_paths_inside_project():
    f = _relativize_finding_paths({"file": "/repo/app/server.py"}, "/repo")
    assert f["file"] == "app/server.py"


def test_relativize_finding_paths_outside_project_uses_basename():
    f = _relativize_finding_paths({"file": "/other/place/leak.py"}, "/repo")
    assert f["file"] == "leak.py"


def test_relativize_finding_paths_leaves_relative_paths():
    f = _relativize_finding_paths({"file": "./app/server.py"}, "/repo")
    assert f["file"] == "app/server.py"


def test_relativize_finding_paths_leaves_unknown_file():
    f = _relativize_finding_paths({"file": "unknown"}, "/repo")
    assert f["file"] == "unknown"


def test_dedupe_by_location_merges_same_file_and_line():
    findings = [
        {"file": "a.py", "line": 1, "severity": "low", "type": "Other", "description": "x"},
        {"file": "a.py", "line": 1, "severity": "high", "type": "SQLi", "description": "y"},
    ]
    merged = _dedupe_by_location(findings)
    assert len(merged) == 1
    assert merged[0]["type"] == "SQLi"


def test_dedupe_by_location_keeps_distinct_rows():
    findings = [
        {"file": "a.py", "line": 1},
        {"file": "a.py", "line": 2},
        {"file": "b.py", "line": 1},
    ]
    assert len(_dedupe_by_location(findings)) == 3


def test_merge_two_findings_prefers_higher_severity_type():
    a = {"severity": "low", "type": "Other", "file": "a.py", "line": 1, "description": "a", "exploitability": ""}
    b = {"severity": "high", "type": "SQLi", "file": "a.py", "line": 1, "description": "b", "exploitability": ""}
    merged = _merge_two_findings(a, b)
    assert merged["type"] == "SQLi"
    assert merged["severity"] == "high"
    assert "Also: a" in merged["description"]


def test_merge_two_findings_skips_duplicate_description_text():
    a = {"severity": "high", "type": "SQLi", "file": "a.py", "line": 1, "description": "same text", "exploitability": ""}
    b = {"severity": "low", "type": "Other", "file": "a.py", "line": 1, "description": "same text", "exploitability": ""}
    merged = _merge_two_findings(a, b)
    assert merged["description"] == "same text"


def test_merge_findings_llm_takes_priority_over_bandit():
    llm = [{"file": "a.py", "line": 1, "type": "SQLi"}]
    bandit = [{"file": "a.py", "line": 1, "type": "Other"}, {"file": "b.py", "line": 2, "type": "Other"}]
    merged = _merge_findings(llm, bandit)
    assert len(merged) == 2
    assert merged[0]["type"] == "SQLi"
    assert merged[1]["file"] == "b.py"


def test_parse_bandit_fallback_maps_known_test_ids():
    raw = (FIXTURES / "bandit_sample.json").read_text()
    findings = _parse_bandit_fallback(raw)
    assert len(findings) == 2
    assert findings[0]["type"] == "CommandInjection"
    assert findings[0]["file"] == "/home/user/app/server.py"
    assert findings[1]["type"] == "SQLi"
    assert findings[1]["severity"] == "medium"


def test_parse_bandit_fallback_empty_input():
    assert _parse_bandit_fallback("") == []


def test_parse_bandit_fallback_malformed_json():
    assert _parse_bandit_fallback("not json") == []
