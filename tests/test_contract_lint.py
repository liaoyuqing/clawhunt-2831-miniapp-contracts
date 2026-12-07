"""契约自身的静态校验：JSON Schema 合法、required 有对应 properties、枚举基线稳定。"""

from __future__ import annotations

import re

from jsonschema import Draft202012Validator

from tools.contract_lib import CONTRACT_DIR, load_pages

PAGES = load_pages()
SIGNUP_STATES = {"pending", "approved", "rejected", "cancelled", "attended", "waitlisted"}
DEMAND_STATES = {"draft", "pending_review", "published", "matched", "closed", "rejected"}
VERIFICATION_STATES = {"unsubmitted", "pending", "approved", "rejected"}
STATUS_FIELD = re.compile(r"(^|\.)(state|status|signup_state|verification_status)$")


def _walk(schema, path=""):
    yield path, schema
    for name, prop in (schema.get("properties") or {}).items():
        yield from _walk(prop, f"{path}.{name}")
    items = schema.get("items")
    if isinstance(items, dict):
        yield from _walk(items, f"{path}[]")


def test_every_contract_is_valid_json_schema():
    for page in PAGES:
        Draft202012Validator.check_schema(page.contract)


def test_required_fields_are_declared_as_properties():
    for page in PAGES:
        for path, schema in _walk(page.contract):
            required = set(schema.get("required") or [])
            declared = set((schema.get("properties") or {}).keys())
            missing = required - declared
            assert not missing, f"页面「{page.name}」{path or '<root>'} required 缺 properties: {sorted(missing)}"


def test_every_page_declares_api_and_cases():
    for page in PAGES:
        assert page.contract["x-page"] == page.key
        api = page.contract["x-api"]
        assert api["method"] == "GET"
        assert api["path"].startswith("/api/mini/")
        for case in page.cases:
            assert case["id"].startswith(page.key + ".")


def _enum_strings(schema):
    return {value for value in schema.get("enum") or [] if isinstance(value, str)}


def test_every_contract_enum_is_complete_and_known():
    known = {"报名状态": SIGNUP_STATES, "需求状态": DEMAND_STATES, "认证状态": VERIFICATION_STATES}
    for page in PAGES:
        for path, schema in _walk(page.contract):
            strings = _enum_strings(schema)
            if not strings or not STATUS_FIELD.search(path):
                continue
            best = max(known.values(), key=lambda expected: len(strings & expected))
            if strings == best:
                continue
            missing = sorted(best - strings)
            extra = sorted(strings - best)
            raise AssertionError(
                f"页面「{page.name}」{path} 枚举不完整：缺 {missing}，多 {extra}"
            )


def test_enum_coverage_matches_pages_that_consume_it():
    counts = {"报名状态": 0, "需求状态": 0, "认证状态": 0}
    for page in PAGES:
        for path, schema in _walk(page.contract):
            strings = _enum_strings(schema)
            if not strings or not STATUS_FIELD.search(path):
                continue
            if strings == SIGNUP_STATES:
                counts["报名状态"] += 1
            elif strings == DEMAND_STATES:
                counts["需求状态"] += 1
            elif strings == VERIFICATION_STATES:
                counts["认证状态"] += 1
    assert counts["报名状态"] >= 3, f"报名状态枚举覆盖不足 3 处：{counts}"
    assert counts["需求状态"] >= 2, f"需求状态枚举覆盖不足 2 处：{counts}"
    assert counts["认证状态"] >= 2, f"认证状态枚举覆盖不足 2 处：{counts}"


def test_no_stray_contract_files():
    actual = sorted(path.name for path in CONTRACT_DIR.glob("*.json"))
    expected = sorted(["_registry.json"] + [page.contract_path.name for page in PAGES])
    assert actual == expected