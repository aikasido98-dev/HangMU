/** When something happened, as P-E §E.10 writes it in Vietnamese: "Vừa xong", "{n} phút",
 * "{n} giờ", "Hôm qua", then "Thứ Bảy, 08/11" within the year, otherwise "08/11/2025". The
 * browser's time zone is the device's (CR-295 §4). */
export type Ago =
  | { key: 'justNow' }
  | { key: 'minutesAgo' | 'hoursAgo'; n: number }
  | { key: 'yesterday' }
  | { key: 'date'; text: string };

function dayOf(at: Date): number {
  return new Date(at.getFullYear(), at.getMonth(), at.getDate()).getTime();
}

export function ago(at: string, now = new Date()): Ago {
  const then = new Date(at);
  const gap = now.getTime() - then.getTime();
  if (gap < 60_000) return { key: 'justNow' };
  if (gap < 3_600_000) return { key: 'minutesAgo', n: Math.floor(gap / 60_000) };
  if (gap < 86_400_000) return { key: 'hoursAgo', n: Math.floor(gap / 3_600_000) };
  if (dayOf(then) === dayOf(now) - 86_400_000) return { key: 'yesterday' };
  const sameYear = then.getFullYear() === now.getFullYear();
  const day = String(then.getDate()).padStart(2, '0');
  const month = String(then.getMonth() + 1).padStart(2, '0');
  if (!sameYear) return { key: 'date', text: `${day}/${month}/${then.getFullYear()}` };
  const weekday = new Intl.DateTimeFormat('vi-VN', { weekday: 'long' }).format(then);
  return { key: 'date', text: `${weekday[0]!.toUpperCase()}${weekday.slice(1)}, ${day}/${month}` };
}
