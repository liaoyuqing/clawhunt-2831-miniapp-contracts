import { request } from '../../utils/request';

interface ButlerCard {
  type: string;
  title: string;
  action_url: string;
}

interface ButlerMessage {
  id: string;
  role: string;
  content: string;
  created_at: string;
  status: string;
  cards: ButlerCard[];
}

interface ButlerConversationPayload {
  conversation_id: string;
  title: string;
  butler: { name: string; avatar_url: string };
  messages: ButlerMessage[];
  has_more: boolean;
  cursor: string | null;
}

export function toButlerChatView(d: ButlerConversationPayload) {
  return {
    conversationId: d.conversation_id,
    title: d.title,
    butlerName: d.butler.name,
    hasMore: d.has_more,
    messages: d.messages.map((msg) => ({
      id: msg.id,
      role: msg.role,
      content: msg.content,
      createdAt: msg.created_at,
      cards: msg.cards.map((card) => ({
        type: card.type,
        title: card.title,
        actionUrl: card.action_url,
      })),
    })),
  };
}

Page({
  data: { view: null as ReturnType<typeof toButlerChatView> | null },
  onLoad() {
    request<ButlerConversationPayload>('/api/mini/butler/conversations/but_9001/messages', {
      query: { limit: 20 },
    }).then((res) => {
      this.setData({ view: toButlerChatView(res.data) });
    });
  },
});
