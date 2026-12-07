"""AC1：12 个页面 × 1 份契约 × 若干用例；每个用例都把真实 HTTP 响应丢进 jsonschema。"""

from __future__ import annotations

import pytest

from tools.contract_lib import CONTRACT_DIR, check_page, load_pages, required_paths

PAGES = load_pages()
EXPECTED_KEYS = [
    "home",
    "activity-list",
    "activity-detail",
    "signup-result",
    "demand-square",
    "demand-detail",
    "demand-publish",
    "verification",
    "profile",
    "my-demands",
    "my-signups",
    "butler-chat",
]


def test_registry_declares_the_twelve_pages():
    assert [page.key for page in PAGES] == EXPECTED_KEYS
    assert len(PAGES) == 12


def test_each_page_has_one_contract_file_and_at_least_one_case():
    for page in PAGES:
        assert page.contract_path.is_file(), f"页面「{page.name}」缺少契约文件"
        assert page.contract_path.parent == CONTRACT_DIR
        assert page.cases, f"页面「{page.name}」的契约没有 x-cases"
        assert page.miniapp_path.is_file(), f"页面「{page.name}」缺少小程序页面源码"


@pytest.mark.parametrize("page", PAGES, ids=[page.key for page in PAGES])
def test_page_contract(page, api_client, api_base_url):
    problems = check_page(api_client, api_base_url, page)
    assert not problems, (
        f"页面「{page.name}」（{page.key}）契约 {page.contract_path.name} 未通过：\n"
        + "\n".join(f"  - {problem}" for problem in problems)
    )


def test_contract_covers_consumed_fields_only():
    """契约必需字段必须非空，避免出现只声明接口、不约束字段的空契约。"""
    for page in PAGES:
        assert required_paths(page.contract), f"页面「{page.name}」契约没有必需字段"
