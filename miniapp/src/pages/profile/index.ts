import { request } from '../../utils/request';
import { VERIFICATION_STATUS_TEXT } from '../../constants/enums';

interface ProfilePayload {
  id: string;
  nickname: string;
  avatar_url: string;
  member_no: string;
  member_since: string;
  company: { name: string; role: string; verified: boolean };
  verification_status: string;
  stats: { signup_count: number; demand_count: number; deal_count: number };
  points: number;
  unread: { messages: number; notifications: number };
}

export function toProfileView(d: ProfilePayload) {
  return {
    nickname: d.nickname,
    avatar: d.avatar_url,
    memberNo: d.member_no,
    memberSince: d.member_since,
    company: d.company.name,
    role: d.company.role,
    verified: d.company.verified,
    verifyText: VERIFICATION_STATUS_TEXT[d.verification_status],
    signupCount: d.stats.signup_count,
    demandCount: d.stats.demand_count,
    dealCount: d.stats.deal_count,
    unread: d.unread.messages,
  };
}

Page({
  data: { view: null as ReturnType<typeof toProfileView> | null },
  onShow() {
    request<ProfilePayload>('/api/mini/me').then((res) => {
      this.setData({ view: toProfileView(res.data) });
    });
  },
});
