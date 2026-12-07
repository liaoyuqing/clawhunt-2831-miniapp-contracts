"""小程序 `/api/mini/*` 接口桩（S3-MINI 消费方契约的测试环境）。

真实 S3-MINI 服务合并前，本服务按契约返回固定测试数据；契约用例只依赖 HTTP 与
`MINI_API_BASE_URL`，换成真实服务不需要改测试代码。请求/响应字段以
`contracts/mini/*.json` 为准。
"""

from __future__ import annotations

from typing import Any

from fastapi import FastAPI, HTTPException, Query

from backend import store
from backend.enums import DEMAND_STATUS_TEXT, signup_state_of

app = FastAPI(title="mini-api-stub", version="1.0.0", docs_url=None, redoc_url=None)


def _paginate(items: list[dict[str, Any]], page: int, page_size: int) -> dict[str, Any]:
    start = (page - 1) * page_size
    chunk = items[start : start + page_size]
    return {
        "items": chunk,
        "page": page,
        "page_size": page_size,
        "total": len(items),
        "has_more": start + len(chunk) < len(items),
    }


def _activity_item(activity: dict[str, Any]) -> dict[str, Any]:
    me = store.member()["id"]
    record = store.signup_of(activity["id"], me)
    state, state_text = signup_state_of(record["state_code"]) if record else (None, None)
    return {
        "id": activity["id"],
        "title": activity["title"],
        "cover_url": activity["cover_url"],
        "start_at": activity["start_at"],
        "end_at": activity["end_at"],
        "venue_name": activity["venue"]["name"],
        "city": activity["venue"]["city"],
        "capacity": activity["capacity"],
        "enrolled_count": activity["enrolled_count"],
        "signup_state": state,
        "signup_state_text": state_text,
        "status": activity["status"],
        "tags": activity.get("tags", []),
    }


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok", "service": "mini-api-stub", "member": store.member()["id"]}


@app.get("/api/mini/home")
def home() -> dict[str, Any]:
    me = store.member()
    published = sorted(
        (a for a in store.activities() if a["status"] == "published"),
        key=lambda a: a["start_at"],
    )
    upcoming = []
    for activity in published[:3]:
        record = store.signup_of(activity["id"], me["id"])
        state, _ = signup_state_of(record["state_code"]) if record else (None, None)
        upcoming.append(
            {
                "id": activity["id"],
                "title": activity["title"],
                "start_at": activity["start_at"],
                "venue_name": activity["venue"]["name"],
                "signup_state": state,
            }
        )
    pending = sum(
        1
        for demand in store.demands()
        if demand["owner"]["member_id"] == me["id"] and demand["status"] == "pending_review"
    )
    return {
        "member": {
            "nickname": me["nickname"],
            "member_no": me["member_no"],
            "avatar_url": me["avatar_url"],
            "verification_status": me["verification_status"],
        },
        "banners": store.banners(),
        "quick_entries": store.quick_entries(),
        "stats": {
            "unread_messages": me["unread"]["messages"],
            "pending_demands": pending,
            "open_activities": len(published),
        },
        "upcoming_activities": upcoming,
    }


@app.get("/api/mini/activities")
def list_activities(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    state: str | None = None,
) -> dict[str, Any]:
    rows = []
    for activity in sorted(store.activities(), key=lambda a: a["start_at"]):
        item = _activity_item(activity)
        if state and item["signup_state"] != state:
            continue
        rows.append(item)
    return _paginate(rows, page, page_size)


@app.get("/api/mini/activities/{activity_id}")
def activity_detail(activity_id: str) -> dict[str, Any]:
    activity = store.activity(activity_id)
    if activity is None:
        raise HTTPException(status_code=404, detail=f"活动不存在: {activity_id}")
    record = store.signup_of(activity_id, store.member()["id"])
    state, state_text = signup_state_of(record["state_code"]) if record else (None, None)
    return {
        "id": activity["id"],
        "title": activity["title"],
        "cover_url": activity["cover_url"],
        "summary": activity["summary"],
        "start_at": activity["start_at"],
        "end_at": activity["end_at"],
        "venue": activity["venue"],
        "capacity": activity["capacity"],
        "enrolled_count": activity["enrolled_count"],
        "signup_state": state,
        "signup_state_text": state_text,
        "signup_deadline": activity["signup_deadline"],
        "organizer": activity["organizer"],
        "agenda": activity["agenda"],
        "notice": activity["notice"],
        "status": activity["status"],
    }


@app.get("/api/mini/signups/{signup_id}")
def signup_detail(signup_id: str) -> dict[str, Any]:
    record = store.signup(signup_id)
    if record is None:
        raise HTTPException(status_code=404, detail=f"报名记录不存在: {signup_id}")
    activity = store.activity(record["activity_id"])
    if activity is None:
        raise HTTPException(status_code=404, detail=f"活动不存在: {record['activity_id']}")
    state, state_text = signup_state_of(record["state_code"])
    return {
        "id": record["id"],
        "activity_id": record["activity_id"],
        "activity_title": activity["title"],
        "venue_name": activity["venue"]["name"],
        "start_at": activity["start_at"],
        "state": state,
        "state_text": state_text,
        "queue_no": record["queue_no"],
        "qr_code_url": record["qr_code_url"],
        "created_at": record["created_at"],
        "check_in_at": record["check_in_at"],
        "can_cancel": record["can_cancel"],
    }


@app.get("/api/mini/demands")
def list_demands(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    category: str | None = None,
    keyword: str | None = None,
) -> dict[str, Any]:
    rows = []
    for demand in store.demands():
        if demand["status"] not in {"published", "matched"}:
            continue
        if category and demand["category"] != category:
            continue
        if keyword and keyword not in demand["title"]:
            continue
        rows.append(
            {
                "id": demand["id"],
                "title": demand["title"],
                "summary": demand["summary"],
                "category": demand["category"],
                "city": demand["city"],
                "budget_min": demand["budget_min"],
                "budget_max": demand["budget_max"],
                "status": demand["status"],
                "created_at": demand["created_at"],
                "view_count": demand["view_count"],
                "quote_count": demand["quote_count"],
            }
        )
    payload = _paginate(rows, page, page_size)
    payload["filters"] = {
        "categories": [c["key"] for c in store.DEMAND_CATEGORIES],
        "cities": [c["name"] for c in store.DEMAND_CITIES],
    }
    return payload


@app.get("/api/mini/demands/form-options")
def demand_form_options() -> dict[str, Any]:
    return {
        "categories": store.DEMAND_CATEGORIES,
        "cities": store.DEMAND_CITIES,
        "budget_ranges": store.DEMAND_BUDGET_RANGES,
        "attachment_limits": store.ATTACHMENT_LIMITS,
        "contact_modes": store.DEMAND_CONTACT_MODES,
    }


@app.get("/api/mini/demands/{demand_id}")
def demand_detail(demand_id: str) -> dict[str, Any]:
    demand = store.demand(demand_id)
    if demand is None:
        raise HTTPException(status_code=404, detail=f"需求不存在: {demand_id}")
    me = store.member()
    visible = me["verification_status"] == "approved"
    return {
        "id": demand["id"],
        "title": demand["title"],
        "summary": demand["summary"],
        "description": demand["description"],
        "category": demand["category"],
        "city": demand["city"],
        "budget_min": demand["budget_min"],
        "budget_max": demand["budget_max"],
        "budget_note": demand["budget_note"],
        "status": demand["status"],
        "created_at": demand["created_at"],
        "updated_at": demand["updated_at"],
        "owner": demand["owner"],
        "contact": {
            "visible": visible,
            "contact_name": demand["contact"]["contact_name"] if visible else None,
            "contact_phone": demand["contact"]["contact_phone"] if visible else None,
        },
        "attachments": demand["attachments"],
    }


@app.get("/api/mini/me/verification")
def my_verification() -> dict[str, Any]:
    return store.verification()


@app.get("/api/mini/me")
def my_profile() -> dict[str, Any]:
    me = store.member()
    return {
        "id": me["id"],
        "nickname": me["nickname"],
        "avatar_url": me["avatar_url"],
        "member_no": me["member_no"],
        "member_since": me["member_since"],
        "company": me["company"],
        "verification_status": me["verification_status"],
        "stats": me["stats"],
        "points": me["points"],
        "unread": me["unread"],
    }


@app.get("/api/mini/me/demands")
def my_demands(page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=50)) -> dict[str, Any]:
    me = store.member()["id"]
    rows = [
        {
            "id": demand["id"],
            "title": demand["title"],
            "status": demand["status"],
            "status_text": DEMAND_STATUS_TEXT.get(demand["status"], "未知状态"),
            "category": demand["category"],
            "created_at": demand["created_at"],
            "view_count": demand["view_count"],
            "quote_count": demand["quote_count"],
        }
        for demand in store.demands()
        if demand["owner"]["member_id"] == me
    ]
    return _paginate(rows, page, page_size)


@app.get("/api/mini/me/signups")
def my_signups(page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=50)) -> dict[str, Any]:
    me = store.member()["id"]
    rows = []
    for record in store.signups():
        if record["member_id"] != me:
            continue
        activity = store.activity(record["activity_id"])
        if activity is None:
            continue
        state, state_text = signup_state_of(record["state_code"])
        rows.append(
            {
                "id": record["id"],
                "activity_id": record["activity_id"],
                "activity_title": activity["title"],
                "start_at": activity["start_at"],
                "venue_name": activity["venue"]["name"],
                "state": state,
                "state_text": state_text,
                "check_in_at": record["check_in_at"],
                "created_at": record["created_at"],
            }
        )
    return _paginate(rows, page, page_size)


@app.get("/api/mini/butler/conversations/{conversation_id}/messages")
def butler_messages(
    conversation_id: str,
    limit: int = Query(20, ge=1, le=50),
) -> dict[str, Any]:
    conversation = store.butler_conversation()
    if conversation["conversation_id"] != conversation_id:
        raise HTTPException(status_code=404, detail=f"会话不存在: {conversation_id}")
    return {
        "conversation_id": conversation["conversation_id"],
        "title": conversation["title"],
        "butler": conversation["butler"],
        "messages": conversation["messages"][-limit:],
        "has_more": conversation["has_more"],
        "cursor": conversation["cursor"],
    }
