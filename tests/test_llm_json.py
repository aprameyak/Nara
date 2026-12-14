import json

import pytest

from nara.utils.llm_json import parse_json_array_from_llm


def test_plain_array():
    assert parse_json_array_from_llm("[1, 2, 3]") == [1, 2, 3]


def test_markdown_fenced_array():
    raw = "```json\n[1, 2, 3]\n```"
    assert parse_json_array_from_llm(raw) == [1, 2, 3]


def test_text_before_and_after_json():
    raw = "Here is the plan:\n[1, 2, 3]\nLet me know if you need more."
    assert parse_json_array_from_llm(raw) == [1, 2, 3]


def test_object_wrapping_findings():
    raw = json.dumps({"findings": [1, 2, 3]})
    assert parse_json_array_from_llm(raw) == [1, 2, 3]


def test_object_wrapping_results():
    raw = json.dumps({"results": [{"a": 1}]})
    assert parse_json_array_from_llm(raw) == [{"a": 1}]


def test_empty_string_raises():
    with pytest.raises(json.JSONDecodeError):
        parse_json_array_from_llm("")


def test_none_raises():
    with pytest.raises(json.JSONDecodeError):
        parse_json_array_from_llm(None)


def test_no_array_raises():
    with pytest.raises(json.JSONDecodeError):
        parse_json_array_from_llm("just some prose, no json here")


def test_strips_think_block_before_array():
    raw = "<think>reasoning about the plan</think>[1, 2, 3]"
    assert parse_json_array_from_llm(raw) == [1, 2, 3]


def test_strips_redacted_thinking_block():
    raw = "<redacted_thinking>internal notes</redacted_thinking>[4, 5]"
    assert parse_json_array_from_llm(raw) == [4, 5]
