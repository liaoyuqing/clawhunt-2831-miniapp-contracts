# 枚举删除演示（AC2 证据）

- 演示命令：`python -m tools.break_enum_demo --value waitlisted --out reports/ac2-enum-removal.md`
- 基线：23 passed / 0 failed（退出码 0）
- 删除的枚举：`5: ("waitlisted", "候补中"),`（backend/enums.py，在临时副本中删除，工作区不受影响）
- 删值后：19 passed / 4 failed（退出码 1）
- 受影响页面：活动列表、活动详情、报名结果、我的报名

## 断言

- 删除 `waitlisted` 后用例必须变红：是
- 失败信息必须点名页面：是
- 核心页面（活动详情、报名结果、我的报名）全部被点名：是

## 复跑原始输出（节选）

```
.........FFF......F....                                                  [100%]
================================== FAILURES ===================================
_________________ test_page_contract[chromium-activity-list] __________________
tests\test_miniapp_contracts.py:42: in test_page_contract
    assert not problems, (
E   AssertionError: 页面「活动列表」（activity-list）契约 activity-list.json 未通过：
E       - 用例 activity-list.page-1 响应 http://127.0.0.1:50738/api/mini/activities 违反契约: 字段 items/5/signup_state: 'unknown' is not one of ['pending', 'approved', 'rejected', 'cancelled', 'attended', 'waitlisted', None]
E   assert not ["用例 activity-list.page-1 响应 http://127.0.0.1:50738/api/mini/activities 违反契约: 字段 items/5/signup_state: 'unknown' is not one of ['pending', 'approved', 'rejected', 'cancelled', 'attended', 'waitlisted', None]"]
________________ test_page_contract[chromium-activity-detail] _________________
tests\test_miniapp_contracts.py:42: in test_page_contract
    assert not problems, (
E   AssertionError: 页面「活动详情」（activity-detail）契约 activity-detail.json 未通过：
E       - 用例 activity-detail.waitlisted 响应 http://127.0.0.1:50738/api/mini/activities/act_1006 违反契约: 字段 signup_state: 'unknown' is not one of ['pending', 'approved', 'rejected', 'cancelled', 'attended', 'waitlisted', None]
E   assert not ["用例 activity-detail.waitlisted 响应 http://127.0.0.1:50738/api/mini/activities/act_1006 违反契约: 字段 signup_state: 'unknown' is not one of ['pending', 'approved', 'rejected', 'cancelled', 'attended', 'waitlisted', None]"]
_________________ test_page_contract[chromium-signup-result] __________________
tests\test_miniapp_contracts.py:42: in test_page_contract
    assert not problems, (
E   AssertionError: 页面「报名结果」（signup-result）契约 signup-result.json 未通过：
E       - 用例 signup-result.waitlisted 响应 http://127.0.0.1:50738/api/mini/signups/sg_2006 违反契约: 字段 state: 'unknown' is not one of ['pending', 'approved', 'rejected', 'cancelled', 'attended', 'waitlisted']
E   assert not ["用例 signup-result.waitlisted 响应 http://127.0.0.1:50738/api/mini/signups/sg_2006 违反契约: 字段 state: 'unknown' is not one of ['pending', 'approved', 'rejected', 'cancelled', 'attended', 'waitlisted']"]
___________________ test_page_contract[chromium-my-signups] ___________________
tests\test_miniapp_contracts.py:42: in test_page_contract
    assert not problems, (
E   AssertionError: 页面「我的报名」（my-signups）契约 my-signups.json 未通过：
E       - 用例 my-signups.page-1 响应 http://127.0.0.1:50738/api/mini/me/signups 违反契约: 字段 items/5/state: 'unknown' is not one of ['pending', 'approved', 'rejected', 'cancelled', 'attended', 'waitlisted']
E   assert not ["用例 my-signups.page-1 响应 http://127.0.0.1:50738/api/mini/me/signups 违反契约: 字段 items/5/state: 'unknown' is not one of ['pending', 'approved', 'rejected', 'cancelled', 'attended', 'waitlisted']"]
=========================== short test summary info ===========================
FAILED tests/test_miniapp_contracts.py::test_page_contract[chromium-activity-list]
FAILED tests/test_miniapp_contracts.py::test_page_contract[chromium-activity-detail]
FAILED tests/test_miniapp_contracts.py::test_page_contract[chromium-signup-result]
FAILED tests/test_miniapp_contracts.py::test_page_contract[chromium-my-signups]
4 failed, 19 passed in 5.21s
```

