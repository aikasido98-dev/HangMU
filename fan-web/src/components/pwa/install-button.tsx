'use client';

import { useTranslations } from 'next-intl';
import { useEffect, useState, useSyncExternalStore } from 'react';

/** Chrome's install event; not in the DOM types. */
interface InstallPrompt extends Event {
  prompt: () => Promise<void>;
  userChoice: Promise<{ outcome: 'accepted' | 'dismissed' }>;
}

const STANDALONE = '(display-mode: standalone)';

function watchInstalled(changed: () => void): () => void {
  const query = window.matchMedia(STANDALONE);
  query.addEventListener('change', changed);
  window.addEventListener('appinstalled', changed);
  return () => {
    query.removeEventListener('change', changed);
    window.removeEventListener('appinstalled', changed);
  };
}

/** "Cài Hang MU" where the browser can install it (Android, Chrome and Edge on computers); never a
 * prompt the person did not ask for (ADR-013 item 3). Says so when it already runs installed. */
export function InstallButton() {
  const t = useTranslations('pwa');
  const installed = useSyncExternalStore(
    watchInstalled,
    () => window.matchMedia(STANDALONE).matches,
    () => false,
  );
  const [prompt, setPrompt] = useState<InstallPrompt | null>(null);

  useEffect(() => {
    const keep = (event: Event) => {
      event.preventDefault();
      setPrompt(event as InstallPrompt);
    };
    window.addEventListener('beforeinstallprompt', keep);
    return () => window.removeEventListener('beforeinstallprompt', keep);
  }, []);

  if (installed) return <p className="muted">{t('installed')}</p>;
  if (!prompt) return null;
  return (
    <button
      type="button"
      onClick={async () => {
        await prompt.prompt();
        setPrompt(null);
      }}
    >
      {t('install')}
    </button>
  );
}
