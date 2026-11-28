// The session clock of every admin screen (19.5): the session ends at the earlier of its maximum
// and the idle limit after the API's last 2xx answer (S5). The shared fetch calls `touched`.

let last = Date.now();
const listeners = new Set<() => void>();

export function touched(): void {
  last = Date.now();
  for (const listener of listeners) listener();
}

export function lastActivity(): number {
  return last;
}

export function subscribe(listener: () => void): () => void {
  listeners.add(listener);
  return () => listeners.delete(listener);
}

/** Whole seconds left, never below 0. */
export function secondsLeft(now: number, active: number, idleSeconds: number, expiresAt: string) {
  const end = Math.min(active + idleSeconds * 1000, Date.parse(expiresAt));
  return Math.max(0, Math.floor((end - now) / 1000));
}

/** 14:59, or 7:59:59 past an hour. */
export function clockText(seconds: number): string {
  const hours = Math.floor(seconds / 3600);
  const minutes = String(Math.floor((seconds % 3600) / 60)).padStart(2, '0');
  const rest = String(seconds % 60).padStart(2, '0');
  return hours > 0 ? `${hours}:${minutes}:${rest}` : `${minutes}:${rest}`;
}
