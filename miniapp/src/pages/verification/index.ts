import { request } from '../../utils/request';
import { VERIFICATION_STATUS_TEXT } from '../../constants/enums';

interface VerificationPayload {
  status: string;
  submitted_at: string;
  reject_reason: string | null;
  can_resubmit: boolean;
  company: { name: string; credit_code: string; contact_name: string; contact_phone: string };
  materials: Array<{ type: string; file_name: string; status: string; uploaded_at: string }>;
}

export function toVerificationView(d: VerificationPayload) {
  return {
    status: d.status,
    statusText: VERIFICATION_STATUS_TEXT[d.status],
    submittedAt: d.submitted_at,
    rejectReason: d.reject_reason,
    canResubmit: d.can_resubmit,
    companyName: d.company.name,
    creditCode: d.company.credit_code,
    materials: d.materials.map((material) => ({
      type: material.type,
      fileName: material.file_name,
      status: material.status,
    })),
  };
}

Page({
  data: { view: null as ReturnType<typeof toVerificationView> | null },
  onShow() {
    request<VerificationPayload>('/api/mini/me/verification').then((res) => {
      this.setData({ view: toVerificationView(res.data) });
    });
  },
});
