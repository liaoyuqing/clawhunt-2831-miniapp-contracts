import { request } from '../../utils/request';
import { VERIFICATION_STATUS_TEXT } from '../../constants/enums';

interface HomePayload {
  member: { nickname: string; avatar_url: string; member_no: string; verification_status: string };
  banners: Array<{ id: string; image_url: string; link_type: string; link_value: string }>;
  quick_entries: Array<{ key: string; title: string; icon_url: string; badge: string | null }>;
  stats: { unread_messages: number; pending_demands: number; open_activities: number };
  upcoming_activities: Array<{ id: string; title: string; start_at: string; venue_name: string }>;
}

/** 首页只渲染这些字段；契约 required 必须与此处完全对应。 */
export function toHomeView(d: HomePayload) {
  return {
    nickname: d.member.nickname,
    verifyText: VERIFICATION_STATUS_TEXT[d.member.verification_status],
    banners: d.banners.map((banner) => ({
      id: banner.id,
      image: banner.image_url,
      link: banner.link_value,
    })),
    entries: d.quick_entries.map((entry) => ({
      key: entry.key,
      title: entry.title,
    })),
    unread: d.stats.unread_messages,
    upcoming: d.upcoming_activities.map((activity) => ({
      id: activity.id,
      title: activity.title,
      startAt: activity.start_at,
    })),
  };
}

Page({
  data: { view: null as ReturnType<typeof toHomeView> | null },
  onShow() {
    request<HomePayload>('/api/mini/home').then((res) => {
      this.setData({ view: toHomeView(res.data) });
    });
  },
});