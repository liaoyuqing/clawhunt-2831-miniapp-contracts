import { request } from '../../utils/request';
import { DEMAND_STATUS_TEXT } from '../../constants/enums';

interface MyDemandItem {
  id: string;
  title: string;
  status: string;
  status_text: string;
  category: string;
  created_at: string;
  view_count: number;
  quote_count: number;
}

interface MyDemandsPayload {
  items: MyDemandItem[];
  page: number;
  total: number;
  has_more: boolean;
}

export function toMyDemandsView(d: MyDemandsPayload) {
  return {
    items: d.items.map((item) => ({
      id: item.id,
      title: item.title,
      status: item.status,
      statusText: DEMAND_STATUS_TEXT[item.status],
      createdAt: item.created_at,
      quotes: item.quote_count,
      views: item.view_count,
    })),
    page: d.page,
    total: d.total,
    hasMore: d.has_more,
  };
}

Page({
  data: { view: null as ReturnType<typeof toMyDemandsView> | null },
  onLoad() {
    request<MyDemandsPayload>('/api/mini/me/demands', { query: { page: 1, page_size: 10 } }).then((res) => {
      this.setData({ view: toMyDemandsView(res.data) });
    });
  },
});
