"""AC3：契约必需字段 ↔ 小程序代码使用点必须一一对应（附 docs/field-usage-matrix.md）。"""

from __future__ import annotations

from tools.usage_matrix import build_report, parse_enum_maps

EXPECTED_PAGES = 12


def test_field_usage_is_one_to_one():
    reports = build_report()
    assert len(reports) == EXPECTED_PAGES
    problems = []
    for report in reports:
        if report.missing_in_code:
            problems.append(f"页面「{report.page.name}」契约必需但小程序未使用: {report.missing_in_code}")
        if report.undeclared_in_contract:
            problems.append(f"页面「{report.page.name}」小程序使用了但契约未声明必需: {report.undeclared_in_contract}")
        if report.unknown_paths:
            problems.append(f"页面「{report.page.name}」使用了契约不存在的字段: {report.unknown_paths}")
        problems.extend(f"页面「{report.page.name}」{message}" for message in report.enum_problems)
    assert not problems, "\n".join(problems)


def test_enum_maps_exist_for_consumed_enums():
    maps = parse_enum_maps()
    assert set(maps) == {"SIGNUP_STATE_TEXT", "DEMAND_STATUS_TEXT", "VERIFICATION_STATUS_TEXT"}
    assert len(maps["SIGNUP_STATE_TEXT"]) == 6
    assert len(maps["DEMAND_STATUS_TEXT"]) == 6
    assert len(maps["VERIFICATION_STATUS_TEXT"]) == 4
