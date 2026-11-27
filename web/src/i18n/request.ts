import { getRequestConfig } from 'next-intl/server';

// The admin speaks Vietnamese only (19.5); times show in Asia/Ho_Chi_Minh (19.5, P-E E.8).
export default getRequestConfig(async () => ({
  locale: 'vi',
  timeZone: 'Asia/Ho_Chi_Minh',
  messages: (await import('../../messages/vi.json')).default,
}));
