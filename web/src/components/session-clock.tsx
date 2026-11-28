'use client';

import { useTranslations } from 'next-intl';
import { useEffect, useState, useSyncExternalStore } from 'react';

import { clockText, lastActivity, secondsLeft, subscribe } from '@/lib/session-clock';

interface Props {
  expiresAt: string;
  idleSeconds: number;
  /** Called once the clock reaches zero. */
  onEnd: () => void;
}

/** The time left in the session, on every screen (19.5, S5). */
export function SessionClock({ expiresAt, idleSeconds, onEnd }: Props) {
  const t = useTranslations('portal');
  const active = useSyncExternalStore(subscribe, lastActivity, lastActivity);
  const [now, setNow] = useState(() => Date.now());
  useEffect(() => {
    const timer = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(timer);
  }, []);
  const left = secondsLeft(now, active, idleSeconds, expiresAt);
  useEffect(() => {
    if (left === 0) onEnd();
  }, [left, onEnd]);
  return (
    <span role="timer" aria-label={t('sessionLeft')} className="session-clock">
      {t('sessionClock', { time: clockText(left) })}
    </span>
  );
}
