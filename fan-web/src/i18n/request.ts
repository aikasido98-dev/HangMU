import { getRequestConfig } from 'next-intl/server';

// Vietnamese only in the MVP; times in Asia/Ho_Chi_Minh (P-E E.8).
export default getRequestConfig(async () => ({
  locale: 'vi',
  timeZone: 'Asia/Ho_Chi_Minh',
  messages: (await import('../../messages/vi.json')).default,
}));
