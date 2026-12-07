# 契约校验运行报告

- 生成时间：2026-12-07 12:45 UTC
- 目标服务：`http://127.0.0.1:52330`（未指定 --base-url 时为内嵌接口桩）
- 运行命令：`python -m tools.check_contracts --report reports/run-report.md`
- 运行环境：Python 3.11.9 / jsonschema 4.26.0 / httpx 0.28.1 / fastapi 0.115.6

| 页面 | 接口 | 用例数 | 契约必需字段路径 | 结果 |
| --- | --- | --- | --- | --- |
| 首页（home） | `GET /api/mini/home` | 1 | 16 | PASS |
| 活动列表（activity-list） | `GET /api/mini/activities` | 1 | 11 | PASS |
| 活动详情（activity-detail） | `GET /api/mini/activities/{activity_id}` | 2 | 17 | PASS |
| 报名结果（signup-result） | `GET /api/mini/signups/{signup_id}` | 2 | 8 | PASS |
| 需求广场（demand-square） | `GET /api/mini/demands` | 1 | 15 | PASS |
| 需求详情（demand-detail） | `GET /api/mini/demands/{demand_id}` | 1 | 22 | PASS |
| 发布需求（demand-publish） | `GET /api/mini/demands/form-options` | 1 | 15 | PASS |
| 认证（verification） | `GET /api/mini/me/verification` | 1 | 11 | PASS |
| 我的（profile） | `GET /api/mini/me` | 1 | 15 | PASS |
| 我的需求（my-demands） | `GET /api/mini/me/demands` | 1 | 10 | PASS |
| 我的报名（my-signups） | `GET /api/mini/me/signups` | 1 | 11 | PASS |
| 管家对话（butler-chat） | `GET /api/mini/butler/conversations/{conversation_id}/messages` | 1 | 14 | PASS |

**页面 12 个 / 用例 14 个 / 契约必需字段路径 165 条 / 失败页面 0 个**

说明：契约校验的是测试环境真实响应，不是对固定样例的断言；接口地址换成真实 S3-MINI 服务即可复用。
