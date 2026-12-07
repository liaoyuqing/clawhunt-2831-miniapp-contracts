import { API_BASE_URL } from '../constants/env';

export interface MiniEnvelope<T> {
  code: number;
  message: string;
  data: T;
  request_id: string;
}

/**
 * 统一请求封装。页面侧只关心 res.data（业务负载），不关心信封字段。
 */
export function request<T>(
  path: string,
  options: { query?: Record<string, string | number>; method?: 'GET' | 'POST' } = {},
): Promise<{ data: T }> {
  const query = options.query ?? {};
  const search = Object.keys(query)
    .map((key) => `${key}=${encodeURIComponent(String(query[key]))}`)
    .join('&');
  const url = `${API_BASE_URL}${path}${search ? `?${search}` : ''}`;
  return new Promise((resolve, reject) => {
    wx.request({
      url,
      method: options.method ?? 'GET',
      success: (res) => resolve({ data: res.data as T }),
      fail: reject,
    });
  });
}
