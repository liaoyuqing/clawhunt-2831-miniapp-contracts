import { request } from '../../utils/request';
import { SIGNUP_STATE_TEXT } from '../../constants/enums';

interface SignupResultPayload {
  id: string;
  activity_id: string;
  activity_title: string;
  venue_name: string;
  start_at: string;
  state: string;
  state_text: string;
  queue_no: string;
  qr_code_url: string;
  created_at: string;
  check_in_at: string | null;
  can_cancel: boolean;
}

export function toSignupResultView(d: SignupResultPayload) {
  return {
    id: d.id,
    activityTitle: d.activity_title,
    venueName: d.venue_name,
    startAt: d.start_at,
    state: d.state,
    stateText: SIGNUP_STATE_TEXT[d.state],
    queueNo: d.queue_no,
    qrCode: d.qr_code_url,
    canCancel: d.can_cancel,
  };
}

Page({
  data: { view: null as ReturnType<typeof toSignupResultView> | null },
  onLoad(query: Record<string, string>) {
    request<SignupResultPayload>(`/api/mini/signups/${query.id}`).then((res) => {
      this.setData({ view: toSignupResultView(res.data) });
    });
  },
});
