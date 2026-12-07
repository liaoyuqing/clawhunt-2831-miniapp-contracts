import { request } from '../../utils/request';
import { SIGNUP_STATE_TEXT } from '../../constants/enums';

interface ActivityDetailPayload {
  id: string;
  title: string;
  cover_url: string;
  summary: string;
  start_at: string;
  end_at: string;
  venue: { name: string; address: string; city: string };
  capacity: number;
  enrolled_count: number;
  signup_state: string | null;
  signup_deadline: string;
  organizer: { brand_name: string; contact_name: string };
  agenda: Array<{ time: string; title: string }>;
  notice: string;
}

export function toActivityDetailView(d: ActivityDetailPayload) {
  return {
    id: d.id,
    title: d.title,
    startAt: d.start_at,
    endAt: d.end_at,
    venueName: d.venue.name,
    city: d.venue.city,
    seats: `${d.enrolled_count}/${d.capacity}`,
    state: d.signup_state,
    stateText: d.signup_state ? SIGNUP_STATE_TEXT[d.signup_state] : '未报名',
    deadline: d.signup_deadline,
    host: d.organizer.brand_name,
    agenda: d.agenda.map((slot) => ({
      time: slot.time,
      title: slot.title,
    })),
    notice: d.notice,
  };
}

Page({
  data: { view: null as ReturnType<typeof toActivityDetailView> | null },
  onLoad(query: Record<string, string>) {
    request<ActivityDetailPayload>(`/api/mini/activities/${query.id}`).then((res) => {
      this.setData({ view: toActivityDetailView(res.data) });
    });
  },
});
