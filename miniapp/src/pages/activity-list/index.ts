import { request } from '../../utils/request';
import { SIGNUP_STATE_TEXT } from '../../constants/enums';

interface ActivityListItem {
  id: string;
  title: string;
  start_at: string;
  venue_name: string;
  signup_state: string | null;
  capacity: number;
  enrolled_count: number;
}

interface ActivityListPayload {
  items: ActivityListItem[];
  page: number;
  page_size: number;
  total: number;
  has_more: boolean;
}

export function toActivityListView(d: ActivityListPayload) {
  return {
    items: d.items.map((item) => ({
      id: item.id,
      title: item.title,
      startAt: item.start_at,
      venue: item.venue_name,
      state: item.signup_state,
      stateText: item.signup_state ? SIGNUP_STATE_TEXT[item.signup_state] : '未报名',
      seats: `${item.enrolled_count}/${item.capacity}`,
    })),
    page: d.page,
    total: d.total,
    hasMore: d.has_more,
  };
}

Page({
  data: {
    view: null as ReturnType<typeof toActivityListView> | null,
    page: 1,
  },
  onLoad() {
    request<ActivityListPayload>('/api/mini/activities', { query: { page: 1, page_size: 10 } }).then((res) => {
      this.setData({ view: toActivityListView(res.data) });
    });
  },
});
