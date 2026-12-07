"""固定测试数据（全部虚构）与查询函数，供接口桩与契约测试共用。"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

DATA_DIR = Path(__file__).resolve().parent / "data"


@lru_cache(maxsize=None)
def _load(name: str) -> Any:
    return json.loads((DATA_DIR / name).read_text(encoding="utf-8"))


def member() -> dict[str, Any]:
    return _load("member.json")["member"]


def verification() -> dict[str, Any]:
    return _load("member.json")["verification"]


def banners() -> list[dict[str, Any]]:
    return _load("home.json")["banners"]


def quick_entries() -> list[dict[str, Any]]:
    return _load("home.json")["quick_entries"]


def activities() -> list[dict[str, Any]]:
    return _load("activities.json")


def signups() -> list[dict[str, Any]]:
    return _load("signups.json")


def demands() -> list[dict[str, Any]]:
    return _load("demands.json")


def butler_conversation() -> dict[str, Any]:
    return _load("butler.json")


def activity(activity_id: str) -> dict[str, Any] | None:
    return next((a for a in activities() if a["id"] == activity_id), None)


def signup(signup_id: str) -> dict[str, Any] | None:
    return next((s for s in signups() if s["id"] == signup_id), None)


def signup_of(activity_id: str, member_id: str) -> dict[str, Any] | None:
    return next(
        (s for s in signups() if s["activity_id"] == activity_id and s["member_id"] == member_id),
        None,
    )


def demand(demand_id: str) -> dict[str, Any] | None:
    return next((d for d in demands() if d["id"] == demand_id), None)


# 发布需求页的下拉选项在真实系统里来自字典表（S3-MINI 未合并前固定在此）。
DEMAND_CATEGORIES = [
    {"key": "venue", "label": "场地合作"},
    {"key": "supply", "label": "供应链"},
    {"key": "marketing", "label": "市场推广"},
    {"key": "tech", "label": "技术服务"},
    {"key": "talent", "label": "人才服务"},
]

DEMAND_CITIES = [
    {"code": "330100", "name": "杭州"},
    {"code": "310000", "name": "上海"},
    {"code": "320500", "name": "苏州"},
    {"code": "440300", "name": "深圳"},
]

DEMAND_BUDGET_RANGES = [
    {"key": "lt_50k", "label": "5 万元以下", "min": 0, "max": 5000000},
    {"key": "50k_200k", "label": "5 - 20 万元", "min": 5000000, "max": 20000000},
    {"key": "gt_200k", "label": "20 万元以上", "min": 20000000, "max": None},
]

DEMAND_CONTACT_MODES = [
    {"key": "verified_only", "label": "仅认证会员可见"},
    {"key": "applied_only", "label": "仅提交对接申请的会员可见"},
    {"key": "public", "label": "广场内公开"},
]

ATTACHMENT_LIMITS = {
    "max_count": 5,
    "max_size_mb": 20,
    "allowed_extensions": ["pdf", "docx", "xlsx", "png", "jpg"],
}
