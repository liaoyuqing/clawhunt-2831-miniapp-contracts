import { request } from '../../utils/request';
import { DEMAND_STATUS_TEXT } from '../../constants/enums';

interface DemandSquareItem {
  id: string;
  title: string;
  category: string;
  city: string;
  budget_min: number;
  budget_max: number | null;
  status: string;
  created_at: string;
}

interface DemandSquarePayload {
  items: DemandSquareItem[];
  page: number;
  total: number;
  has_more: boolean;
  filters: { categories: string[]; cities: string[] };
}

export function toDemandSquareView(d: DemandSquarePayload) {
  return {
    items: d.items.map((item) => ({
      id: item.id,
      title: item.title,
      category: item.category,
      city: item.city,
      budgetMin: item.budget_min,
      budgetMax: item.budget_max,
      status: item.status,
      statusText: DEMAND_STATUS_TEXT[item.status],
      createdAt: item.created_at,
    })),
    page: d.page,
    total: d.total,
    hasMore: d.has_more,
    categories: d.filters.categories,
    cities: d.filters.cities,
  };
}

Page({
  data: { view: null as ReturnType<typeof toDemandSquareView> | null },
  onLoad() {
    request<DemandSquarePayload>('/api/mini/demands', { query: { page: 1, page_size: 10 } }).then((res) => {
      this.setData({ view: toDemandSquareView(res.data) });
    });
  },
});
