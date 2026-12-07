# 页面 × 字段对照表（自动生成）

由 `python -m tools.usage_matrix` 生成；不要手改。左边是契约 `required` 展开后的路径，
右边是小程序页面里真正读取该字段的位置（文件:行）。两边必须完全相等：

- 契约声明为必需、小程序却没读 → 契约过度约束；
- 小程序读了、契约却没声明必需 → 契约漏声明。

| 页面 | 契约文件 | 接口 | 必需字段数 | 用例数 |
| --- | --- | --- | --- | --- |
| 首页（home） | contracts/mini/home.json | `GET /api/mini/home` | 16 | 1 |
| 活动列表（activity-list） | contracts/mini/activity-list.json | `GET /api/mini/activities` | 11 | 1 |
| 活动详情（activity-detail） | contracts/mini/activity-detail.json | `GET /api/mini/activities/{activity_id}` | 17 | 2 |
| 报名结果（signup-result） | contracts/mini/signup-result.json | `GET /api/mini/signups/{signup_id}` | 8 | 2 |
| 需求广场（demand-square） | contracts/mini/demand-square.json | `GET /api/mini/demands` | 15 | 1 |
| 需求详情（demand-detail） | contracts/mini/demand-detail.json | `GET /api/mini/demands/{demand_id}` | 22 | 1 |
| 发布需求（demand-publish） | contracts/mini/demand-publish.json | `GET /api/mini/demands/form-options` | 15 | 1 |
| 认证（verification） | contracts/mini/verification.json | `GET /api/mini/me/verification` | 11 | 1 |
| 我的（profile） | contracts/mini/profile.json | `GET /api/mini/me` | 15 | 1 |
| 我的需求（my-demands） | contracts/mini/my-demands.json | `GET /api/mini/me/demands` | 10 | 1 |
| 我的报名（my-signups） | contracts/mini/my-signups.json | `GET /api/mini/me/signups` | 11 | 1 |
| 管家对话（butler-chat） | contracts/mini/butler-chat.json | `GET /api/mini/butler/conversations/{conversation_id}/messages` | 14 | 1 |

## 首页（home）

- 契约：`contracts/mini/home.json`
- 接口：`GET /api/mini/home`
- 小程序页面：`miniapp/src/pages/home/index.ts`

| 必需字段路径 | 小程序使用点 | 枚举 |
| --- | --- | --- |
| `member` | `miniapp/src/pages/home/index.ts:15` | — |
| `member.nickname` | `miniapp/src/pages/home/index.ts:15` | — |
| `member.verification_status` | `miniapp/src/pages/home/index.ts:16` | unsubmitted, pending, approved, rejected |
| `banners` | `miniapp/src/pages/home/index.ts:17` | — |
| `banners[].id` | `miniapp/src/pages/home/index.ts:18` | — |
| `banners[].image_url` | `miniapp/src/pages/home/index.ts:19` | — |
| `banners[].link_value` | `miniapp/src/pages/home/index.ts:20` | — |
| `quick_entries` | `miniapp/src/pages/home/index.ts:22` | — |
| `quick_entries[].key` | `miniapp/src/pages/home/index.ts:23` | — |
| `quick_entries[].title` | `miniapp/src/pages/home/index.ts:24` | — |
| `stats` | `miniapp/src/pages/home/index.ts:26` | — |
| `stats.unread_messages` | `miniapp/src/pages/home/index.ts:26` | — |
| `upcoming_activities` | `miniapp/src/pages/home/index.ts:27` | — |
| `upcoming_activities[].id` | `miniapp/src/pages/home/index.ts:28` | — |
| `upcoming_activities[].title` | `miniapp/src/pages/home/index.ts:29` | — |
| `upcoming_activities[].start_at` | `miniapp/src/pages/home/index.ts:30` | — |

## 活动列表（activity-list）

- 契约：`contracts/mini/activity-list.json`
- 接口：`GET /api/mini/activities`
- 小程序页面：`miniapp/src/pages/activity-list/index.ts`

| 必需字段路径 | 小程序使用点 | 枚举 |
| --- | --- | --- |
| `items` | `miniapp/src/pages/activity-list/index.ts:24` | — |
| `items[].id` | `miniapp/src/pages/activity-list/index.ts:25` | — |
| `items[].title` | `miniapp/src/pages/activity-list/index.ts:26` | — |
| `items[].start_at` | `miniapp/src/pages/activity-list/index.ts:27` | — |
| `items[].venue_name` | `miniapp/src/pages/activity-list/index.ts:28` | — |
| `items[].signup_state` | `miniapp/src/pages/activity-list/index.ts:29` | pending, approved, rejected, cancelled, attended, waitlisted, None |
| `items[].capacity` | `miniapp/src/pages/activity-list/index.ts:31` | — |
| `items[].enrolled_count` | `miniapp/src/pages/activity-list/index.ts:31` | — |
| `page` | `miniapp/src/pages/activity-list/index.ts:33` | — |
| `total` | `miniapp/src/pages/activity-list/index.ts:34` | — |
| `has_more` | `miniapp/src/pages/activity-list/index.ts:35` | — |

## 活动详情（activity-detail）

- 契约：`contracts/mini/activity-detail.json`
- 接口：`GET /api/mini/activities/{activity_id}`
- 小程序页面：`miniapp/src/pages/activity-detail/index.ts`

| 必需字段路径 | 小程序使用点 | 枚举 |
| --- | --- | --- |
| `id` | `miniapp/src/pages/activity-detail/index.ts:23` | — |
| `title` | `miniapp/src/pages/activity-detail/index.ts:24` | — |
| `start_at` | `miniapp/src/pages/activity-detail/index.ts:25` | — |
| `end_at` | `miniapp/src/pages/activity-detail/index.ts:26` | — |
| `venue` | `miniapp/src/pages/activity-detail/index.ts:27` | — |
| `venue.name` | `miniapp/src/pages/activity-detail/index.ts:27` | — |
| `venue.city` | `miniapp/src/pages/activity-detail/index.ts:28` | — |
| `capacity` | `miniapp/src/pages/activity-detail/index.ts:29` | — |
| `enrolled_count` | `miniapp/src/pages/activity-detail/index.ts:29` | — |
| `signup_state` | `miniapp/src/pages/activity-detail/index.ts:30` | pending, approved, rejected, cancelled, attended, waitlisted, None |
| `signup_deadline` | `miniapp/src/pages/activity-detail/index.ts:32` | — |
| `organizer` | `miniapp/src/pages/activity-detail/index.ts:33` | — |
| `organizer.brand_name` | `miniapp/src/pages/activity-detail/index.ts:33` | — |
| `agenda` | `miniapp/src/pages/activity-detail/index.ts:34` | — |
| `agenda[].time` | `miniapp/src/pages/activity-detail/index.ts:35` | — |
| `agenda[].title` | `miniapp/src/pages/activity-detail/index.ts:36` | — |
| `notice` | `miniapp/src/pages/activity-detail/index.ts:38` | — |

## 报名结果（signup-result）

- 契约：`contracts/mini/signup-result.json`
- 接口：`GET /api/mini/signups/{signup_id}`
- 小程序页面：`miniapp/src/pages/signup-result/index.ts`

| 必需字段路径 | 小程序使用点 | 枚举 |
| --- | --- | --- |
| `id` | `miniapp/src/pages/signup-result/index.ts:21` | — |
| `activity_title` | `miniapp/src/pages/signup-result/index.ts:22` | — |
| `venue_name` | `miniapp/src/pages/signup-result/index.ts:23` | — |
| `start_at` | `miniapp/src/pages/signup-result/index.ts:24` | — |
| `state` | `miniapp/src/pages/signup-result/index.ts:25` | pending, approved, rejected, cancelled, attended, waitlisted |
| `qr_code_url` | `miniapp/src/pages/signup-result/index.ts:28` | — |
| `queue_no` | `miniapp/src/pages/signup-result/index.ts:27` | — |
| `can_cancel` | `miniapp/src/pages/signup-result/index.ts:29` | — |

## 需求广场（demand-square）

- 契约：`contracts/mini/demand-square.json`
- 接口：`GET /api/mini/demands`
- 小程序页面：`miniapp/src/pages/demand-square/index.ts`

| 必需字段路径 | 小程序使用点 | 枚举 |
| --- | --- | --- |
| `items` | `miniapp/src/pages/demand-square/index.ts:25` | — |
| `items[].id` | `miniapp/src/pages/demand-square/index.ts:26` | — |
| `items[].title` | `miniapp/src/pages/demand-square/index.ts:27` | — |
| `items[].category` | `miniapp/src/pages/demand-square/index.ts:28` | — |
| `items[].city` | `miniapp/src/pages/demand-square/index.ts:29` | — |
| `items[].budget_min` | `miniapp/src/pages/demand-square/index.ts:30` | — |
| `items[].budget_max` | `miniapp/src/pages/demand-square/index.ts:31` | — |
| `items[].status` | `miniapp/src/pages/demand-square/index.ts:32` | draft, pending_review, published, matched, closed, rejected |
| `items[].created_at` | `miniapp/src/pages/demand-square/index.ts:34` | — |
| `page` | `miniapp/src/pages/demand-square/index.ts:36` | — |
| `total` | `miniapp/src/pages/demand-square/index.ts:37` | — |
| `has_more` | `miniapp/src/pages/demand-square/index.ts:38` | — |
| `filters` | `miniapp/src/pages/demand-square/index.ts:39` | — |
| `filters.categories` | `miniapp/src/pages/demand-square/index.ts:39` | — |
| `filters.cities` | `miniapp/src/pages/demand-square/index.ts:40` | — |

## 需求详情（demand-detail）

- 契约：`contracts/mini/demand-detail.json`
- 接口：`GET /api/mini/demands/{demand_id}`
- 小程序页面：`miniapp/src/pages/demand-detail/index.ts`

| 必需字段路径 | 小程序使用点 | 枚举 |
| --- | --- | --- |
| `id` | `miniapp/src/pages/demand-detail/index.ts:21` | — |
| `title` | `miniapp/src/pages/demand-detail/index.ts:22` | — |
| `summary` | `miniapp/src/pages/demand-detail/index.ts:23` | — |
| `description` | `miniapp/src/pages/demand-detail/index.ts:24` | — |
| `category` | `miniapp/src/pages/demand-detail/index.ts:25` | — |
| `city` | `miniapp/src/pages/demand-detail/index.ts:26` | — |
| `budget_min` | `miniapp/src/pages/demand-detail/index.ts:27` | — |
| `budget_max` | `miniapp/src/pages/demand-detail/index.ts:28` | — |
| `status` | `miniapp/src/pages/demand-detail/index.ts:29` | draft, pending_review, published, matched, closed, rejected |
| `created_at` | `miniapp/src/pages/demand-detail/index.ts:30` | — |
| `owner` | `miniapp/src/pages/demand-detail/index.ts:31` | — |
| `owner.nickname` | `miniapp/src/pages/demand-detail/index.ts:31` | — |
| `owner.company_name` | `miniapp/src/pages/demand-detail/index.ts:32` | — |
| `owner.verified` | `miniapp/src/pages/demand-detail/index.ts:33` | — |
| `contact` | `miniapp/src/pages/demand-detail/index.ts:34` | — |
| `contact.visible` | `miniapp/src/pages/demand-detail/index.ts:34` | — |
| `contact.contact_name` | `miniapp/src/pages/demand-detail/index.ts:35` | — |
| `contact.contact_phone` | `miniapp/src/pages/demand-detail/index.ts:36` | — |
| `attachments` | `miniapp/src/pages/demand-detail/index.ts:37` | — |
| `attachments[].id` | `miniapp/src/pages/demand-detail/index.ts:38` | — |
| `attachments[].file_name` | `miniapp/src/pages/demand-detail/index.ts:39` | — |
| `attachments[].download_url` | `miniapp/src/pages/demand-detail/index.ts:40` | — |

## 发布需求（demand-publish）

- 契约：`contracts/mini/demand-publish.json`
- 接口：`GET /api/mini/demands/form-options`
- 小程序页面：`miniapp/src/pages/demand-publish/index.ts`

| 必需字段路径 | 小程序使用点 | 枚举 |
| --- | --- | --- |
| `categories` | `miniapp/src/pages/demand-publish/index.ts:13` | — |
| `categories[].key` | `miniapp/src/pages/demand-publish/index.ts:13` | — |
| `categories[].label` | `miniapp/src/pages/demand-publish/index.ts:13` | — |
| `cities` | `miniapp/src/pages/demand-publish/index.ts:14` | — |
| `cities[].code` | `miniapp/src/pages/demand-publish/index.ts:14` | — |
| `cities[].name` | `miniapp/src/pages/demand-publish/index.ts:14` | — |
| `budget_ranges` | `miniapp/src/pages/demand-publish/index.ts:15` | — |
| `budget_ranges[].key` | `miniapp/src/pages/demand-publish/index.ts:15` | — |
| `budget_ranges[].label` | `miniapp/src/pages/demand-publish/index.ts:15` | — |
| `attachment_limits` | `miniapp/src/pages/demand-publish/index.ts:16` | — |
| `attachment_limits.max_count` | `miniapp/src/pages/demand-publish/index.ts:16` | — |
| `attachment_limits.max_size_mb` | `miniapp/src/pages/demand-publish/index.ts:17` | — |
| `contact_modes` | `miniapp/src/pages/demand-publish/index.ts:18` | — |
| `contact_modes[].key` | `miniapp/src/pages/demand-publish/index.ts:18` | — |
| `contact_modes[].label` | `miniapp/src/pages/demand-publish/index.ts:18` | — |

## 认证（verification）

- 契约：`contracts/mini/verification.json`
- 接口：`GET /api/mini/me/verification`
- 小程序页面：`miniapp/src/pages/verification/index.ts`

| 必需字段路径 | 小程序使用点 | 枚举 |
| --- | --- | --- |
| `status` | `miniapp/src/pages/verification/index.ts:15` | unsubmitted, pending, approved, rejected |
| `submitted_at` | `miniapp/src/pages/verification/index.ts:17` | — |
| `reject_reason` | `miniapp/src/pages/verification/index.ts:18` | — |
| `can_resubmit` | `miniapp/src/pages/verification/index.ts:19` | — |
| `company` | `miniapp/src/pages/verification/index.ts:20` | — |
| `company.name` | `miniapp/src/pages/verification/index.ts:20` | — |
| `company.credit_code` | `miniapp/src/pages/verification/index.ts:21` | — |
| `materials` | `miniapp/src/pages/verification/index.ts:22` | — |
| `materials[].type` | `miniapp/src/pages/verification/index.ts:23` | — |
| `materials[].file_name` | `miniapp/src/pages/verification/index.ts:24` | — |
| `materials[].status` | `miniapp/src/pages/verification/index.ts:25` | — |

## 我的（profile）

- 契约：`contracts/mini/profile.json`
- 接口：`GET /api/mini/me`
- 小程序页面：`miniapp/src/pages/profile/index.ts`

| 必需字段路径 | 小程序使用点 | 枚举 |
| --- | --- | --- |
| `nickname` | `miniapp/src/pages/profile/index.ts:19` | — |
| `avatar_url` | `miniapp/src/pages/profile/index.ts:20` | — |
| `member_no` | `miniapp/src/pages/profile/index.ts:21` | — |
| `member_since` | `miniapp/src/pages/profile/index.ts:22` | — |
| `company` | `miniapp/src/pages/profile/index.ts:23` | — |
| `company.name` | `miniapp/src/pages/profile/index.ts:23` | — |
| `company.role` | `miniapp/src/pages/profile/index.ts:24` | — |
| `company.verified` | `miniapp/src/pages/profile/index.ts:25` | — |
| `verification_status` | `miniapp/src/pages/profile/index.ts:26` | unsubmitted, pending, approved, rejected |
| `stats` | `miniapp/src/pages/profile/index.ts:27` | — |
| `stats.signup_count` | `miniapp/src/pages/profile/index.ts:27` | — |
| `stats.demand_count` | `miniapp/src/pages/profile/index.ts:28` | — |
| `stats.deal_count` | `miniapp/src/pages/profile/index.ts:29` | — |
| `unread` | `miniapp/src/pages/profile/index.ts:30` | — |
| `unread.messages` | `miniapp/src/pages/profile/index.ts:30` | — |

## 我的需求（my-demands）

- 契约：`contracts/mini/my-demands.json`
- 接口：`GET /api/mini/me/demands`
- 小程序页面：`miniapp/src/pages/my-demands/index.ts`

| 必需字段路径 | 小程序使用点 | 枚举 |
| --- | --- | --- |
| `items` | `miniapp/src/pages/my-demands/index.ts:24` | — |
| `items[].id` | `miniapp/src/pages/my-demands/index.ts:25` | — |
| `items[].title` | `miniapp/src/pages/my-demands/index.ts:26` | — |
| `items[].status` | `miniapp/src/pages/my-demands/index.ts:27` | draft, pending_review, published, matched, closed, rejected |
| `items[].created_at` | `miniapp/src/pages/my-demands/index.ts:29` | — |
| `items[].quote_count` | `miniapp/src/pages/my-demands/index.ts:30` | — |
| `items[].view_count` | `miniapp/src/pages/my-demands/index.ts:31` | — |
| `page` | `miniapp/src/pages/my-demands/index.ts:33` | — |
| `total` | `miniapp/src/pages/my-demands/index.ts:34` | — |
| `has_more` | `miniapp/src/pages/my-demands/index.ts:35` | — |

## 我的报名（my-signups）

- 契约：`contracts/mini/my-signups.json`
- 接口：`GET /api/mini/me/signups`
- 小程序页面：`miniapp/src/pages/my-signups/index.ts`

| 必需字段路径 | 小程序使用点 | 枚举 |
| --- | --- | --- |
| `items` | `miniapp/src/pages/my-signups/index.ts:25` | — |
| `items[].id` | `miniapp/src/pages/my-signups/index.ts:26` | — |
| `items[].activity_title` | `miniapp/src/pages/my-signups/index.ts:27` | — |
| `items[].start_at` | `miniapp/src/pages/my-signups/index.ts:28` | — |
| `items[].venue_name` | `miniapp/src/pages/my-signups/index.ts:29` | — |
| `items[].state` | `miniapp/src/pages/my-signups/index.ts:30` | pending, approved, rejected, cancelled, attended, waitlisted |
| `items[].check_in_at` | `miniapp/src/pages/my-signups/index.ts:32` | — |
| `items[].created_at` | `miniapp/src/pages/my-signups/index.ts:33` | — |
| `page` | `miniapp/src/pages/my-signups/index.ts:35` | — |
| `total` | `miniapp/src/pages/my-signups/index.ts:36` | — |
| `has_more` | `miniapp/src/pages/my-signups/index.ts:37` | — |

## 管家对话（butler-chat）

- 契约：`contracts/mini/butler-chat.json`
- 接口：`GET /api/mini/butler/conversations/{conversation_id}/messages`
- 小程序页面：`miniapp/src/pages/butler-chat/index.ts`

| 必需字段路径 | 小程序使用点 | 枚举 |
| --- | --- | --- |
| `conversation_id` | `miniapp/src/pages/butler-chat/index.ts:29` | — |
| `title` | `miniapp/src/pages/butler-chat/index.ts:30` | — |
| `butler` | `miniapp/src/pages/butler-chat/index.ts:31` | — |
| `butler.name` | `miniapp/src/pages/butler-chat/index.ts:31` | — |
| `has_more` | `miniapp/src/pages/butler-chat/index.ts:32` | — |
| `messages` | `miniapp/src/pages/butler-chat/index.ts:33` | — |
| `messages[].id` | `miniapp/src/pages/butler-chat/index.ts:34` | — |
| `messages[].role` | `miniapp/src/pages/butler-chat/index.ts:35` | butler, member |
| `messages[].content` | `miniapp/src/pages/butler-chat/index.ts:36` | — |
| `messages[].created_at` | `miniapp/src/pages/butler-chat/index.ts:37` | — |
| `messages[].cards` | `miniapp/src/pages/butler-chat/index.ts:38` | — |
| `messages[].cards[].type` | `miniapp/src/pages/butler-chat/index.ts:39` | — |
| `messages[].cards[].title` | `miniapp/src/pages/butler-chat/index.ts:40` | — |
| `messages[].cards[].action_url` | `miniapp/src/pages/butler-chat/index.ts:41` | — |
