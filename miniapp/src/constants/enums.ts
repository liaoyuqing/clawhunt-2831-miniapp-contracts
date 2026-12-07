/**
 * 服务端枚举的展示文案。键集合必须与 contracts/mini/*.json 里的 enum 完全一致，
 * tools/usage_matrix.py 会逐字段比对（多一个或少一个都算失败）。
 */

export const SIGNUP_STATE_TEXT: Record<string, string> = {
  pending: '待审核',
  approved: '已通过',
  rejected: '未通过',
  cancelled: '已取消',
  attended: '已参加',
  waitlisted: '候补中',
};

export const DEMAND_STATUS_TEXT: Record<string, string> = {
  draft: '草稿',
  pending_review: '审核中',
  published: '展示中',
  matched: '已撮合',
  closed: '已关闭',
  rejected: '已驳回',
};

export const VERIFICATION_STATUS_TEXT: Record<string, string> = {
  unsubmitted: '未提交',
  pending: '认证审核中',
  approved: '已认证',
  rejected: '认证未通过',
};
