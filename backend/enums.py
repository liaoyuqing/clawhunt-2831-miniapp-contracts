"""枚举词表：`/api/mini/*` 对外枚举的唯一来源（与 contracts/mini/*.json 的 enum 对应）。

活动报名状态在库中以 smallint 码存放（SIGNUP_STATE_CODES），接口出口才映射成字符串。
删除本表中的一项，会让已有记录的出口值退化为 `unknown` 哨兵，消费方契约随即拒绝该响应——
`tools/break_enum_demo.py` 就是按这个机制演示「后端删枚举 → 哪个页面红」。
"""

from __future__ import annotations

# 0..5 -> (对外枚举值, 界面文案)。顺序沿用活动报名状态机。
SIGNUP_STATE_CODES: dict[int, tuple[str, str]] = {
    0: ("pending", "待审核"),
    1: ("approved", "已通过"),
    2: ("rejected", "未通过"),
    3: ("cancelled", "已取消"),
    4: ("attended", "已参加"),
    5: ("waitlisted", "候补中"),
}

UNKNOWN_SIGNUP_STATE: tuple[str, str] = ("unknown", "未知状态")

# 需求状态机（发布 -> 审核 -> 撮合 -> 关闭）。
DEMAND_STATUS_TEXT: dict[str, str] = {
    "draft": "草稿",
    "pending_review": "审核中",
    "published": "展示中",
    "matched": "已撮合",
    "closed": "已关闭",
    "rejected": "已驳回",
}


def signup_state_of(code: int) -> tuple[str, str]:
    """把库里的 smallint 码翻译成对外枚举值；码不存在时返回 unknown 哨兵。"""
    return SIGNUP_STATE_CODES.get(code, UNKNOWN_SIGNUP_STATE)
