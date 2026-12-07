import { request } from '../../utils/request';
import { SIGNUP_STATE_TEXT } from '../../constants/enums';

interface MySignupItem {
  id: string;
  activity_id: string;
  activity_title: string;
  start_at: string;
  venue_name: string;
  state: string;
  state_text: string;
  check_in_at: string | null;
  created_at: string;
}

interface MySignupsPayload {
  items: MySignupItem[];
  page: number;
  total: number;
  has_more: boolean;
}

export function toMySignupsView(d: MySignupsPayload) {
  return {
    items: d.items.map((item) => ({
      id: item.id,
      activityTitle: item.activity_title,
      startAt: item.start_at,
      venue: item.venue_name,
      state: item.state,
      stateText: SIGNUP_STATE_TEXT[item.state],
      checkInAt: item.check_in_at,
      createdAt: item.created_at,
    })),
    page: d.page,
    total: d.total,
    hasMore: d.has_more,
  };
}

Page({
  data: { view: null as ReturnType<typeof toMySignupsView> | null },
  onLoad() {
    request<MySignupsPayload>('/api/mini/me/signups', { query: { page: 1, page_size: 10 } }).then((res) => {
      this.setData({ view: toMySignupsView(res.data) });
    });
  },
});
