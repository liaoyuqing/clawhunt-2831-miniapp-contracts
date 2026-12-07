import { request } from '../../utils/request';

interface FormOptionsPayload {
  categories: Array<{ key: string; label: string }>;
  cities: Array<{ code: string; name: string }>;
  budget_ranges: Array<{ key: string; label: string; min: number; max: number | null }>;
  attachment_limits: { max_count: number; max_size_mb: number; allowed_extensions: string[] };
  contact_modes: Array<{ key: string; label: string }>;
}

export function toDemandPublishView(d: FormOptionsPayload) {
  return {
    categories: d.categories.map((category) => ({ key: category.key, label: category.label })),
    cities: d.cities.map((city) => ({ code: city.code, name: city.name })),
    budgets: d.budget_ranges.map((range) => ({ key: range.key, label: range.label })),
    maxCount: d.attachment_limits.max_count,
    maxSize: d.attachment_limits.max_size_mb,
    contactModes: d.contact_modes.map((mode) => ({ key: mode.key, label: mode.label })),
  };
}

Page({
  data: { view: null as ReturnType<typeof toDemandPublishView> | null },
  onLoad() {
    request<FormOptionsPayload>('/api/mini/demands/form-options').then((res) => {
      this.setData({ view: toDemandPublishView(res.data) });
    });
  },
});
