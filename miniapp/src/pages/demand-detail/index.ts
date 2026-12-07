import { request } from '../../utils/request';

interface DemandDetailPayload {
  id: string;
  title: string;
  summary: string;
  description: string;
  category: string;
  city: string;
  budget_min: number;
  budget_max: number | null;
  status: string;
  created_at: string;
  owner: { nickname: string; company_name: string; verified: boolean };
  contact: { visible: boolean; contact_name: string | null; contact_phone: string | null };
  attachments: Array<{ id: string; file_name: string; download_url: string }>;
}

export function toDemandDetailView(d: DemandDetailPayload) {
  return {
    id: d.id,
    title: d.title,
    summary: d.summary,
    description: d.description,
    category: d.category,
    city: d.city,
    budgetMin: d.budget_min,
    budgetMax: d.budget_max,
    status: d.status,
    createdAt: d.created_at,
    ownerName: d.owner.nickname,
    ownerCompany: d.owner.company_name,
    ownerVerified: d.owner.verified,
    contactVisible: d.contact.visible,
    contactName: d.contact.contact_name,
    contactPhone: d.contact.contact_phone,
    attachments: d.attachments.map((file) => ({
      id: file.id,
      name: file.file_name,
      url: file.download_url,
    })),
  };
}

Page({
  data: { view: null as ReturnType<typeof toDemandDetailView> | null },
  onLoad(query: Record<string, string>) {
    request<DemandDetailPayload>(`/api/mini/demands/${query.id}`).then((res) => {
      this.setData({ view: toDemandDetailView(res.data) });
    });
  },
});
