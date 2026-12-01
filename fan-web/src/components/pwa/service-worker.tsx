'use client';

import { useTranslations } from 'next-intl';
import { useEffect, useState } from 'react';

/** Registers /sw.js and, when a new version is waiting, offers "Tải lại" (ADR-013 item 3). In
 * development the service worker stays off unless NEXT_PUBLIC_HM_SW=1, so it never serves stale
 * code while code changes. */
export function ServiceWorker() {
  const t = useTranslations('pwa');
  const [waiting, setWaiting] = useState<ServiceWorker | null>(null);

  useEffect(() => {
    const enabled =
      process.env.NODE_ENV === 'production' || process.env.NEXT_PUBLIC_HM_SW === '1';
    if (!enabled || !('serviceWorker' in navigator)) return;
    let reloading = false;
    const onTakeOver = () => {
      if (reloading) return;
      reloading = true;
      window.location.reload();
    };
    navigator.serviceWorker.addEventListener('controllerchange', onTakeOver);
    void navigator.serviceWorker.register('/sw.js', { scope: '/' }).then((registration) => {
      if (registration.waiting && navigator.serviceWorker.controller) {
        setWaiting(registration.waiting);
      }
      registration.addEventListener('updatefound', () => {
        const next = registration.installing;
        next?.addEventListener('statechange', () => {
          if (next.state === 'installed' && navigator.serviceWorker.controller) setWaiting(next);
        });
      });
    });
    return () => navigator.serviceWorker.removeEventListener('controllerchange', onTakeOver);
  }, []);

  if (!waiting) return null;
  return (
    <div role="status" className="banner">
      <span>{t('updateReady')}</span>
      <button type="button" onClick={() => waiting.postMessage('take-over')}>
        {t('reload')}
      </button>
    </div>
  );
}
