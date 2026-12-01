'use client';

import Link from 'next/link';
import { usePathname, useRouter } from 'next/navigation';
import { useTranslations } from 'next-intl';
import type { ReactNode } from 'react';

/** The tabs whose screens exist, in the order of DEC-016 (Home, Community, Match, AI, Profile);
 * no placeholder tab (DEC-064 item 14). Match and AI join with their slices. */
const TABS = [
  { href: '/home', label: 'homeTab', icon: 'M4 11 12 4l8 7v9h-5v-6H9v6H4z' },
  { href: '/community', label: 'communityTab', icon: 'M4 5h16v10H9l-5 4zm3 4h10M7 12h6' },
  { href: '/profile', label: 'profileTab', icon: 'M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8zm-8 8a8 6 0 0 1 16 0' },
] as const;

function tabOf(path: string) {
  return TABS.find((tab) => path === tab.href || path.startsWith(`${tab.href}/`));
}

/** The frame of every screen after sign-in (ADR-013 item 4, P-E E.1): the header with the name and
 * "Mạng xã hội" (HM-LEGAL-009), the tabs at the bottom of a phone, on the left from 768 px, and a
 * side column from 1200 px. Tapping the open tab scrolls to the top, then goes to its root
 * (HM-NAV-002). */
export function AppShell({ children, aside }: { children: ReactNode; aside?: ReactNode }) {
  const t = useTranslations('shell');
  const path = usePathname();
  const router = useRouter();
  const open = tabOf(path);
  return (
    <div className="shell">
      <header className="appbar">
        <Link href="/home" className="brand">
          <span className="brand-name">Hang MU</span>
          <span className="brand-kind">{t('appKind')}</span>
        </Link>
      </header>
      <nav className="tabs" aria-label={t('tabs')}>
        {TABS.map((tab) => {
          const current = open?.href === tab.href;
          return (
            <Link
              key={tab.href}
              href={tab.href}
              aria-current={current ? 'page' : undefined}
              onClick={(event) => {
                if (!current) return;
                event.preventDefault();
                if (window.scrollY > 0) window.scrollTo({ top: 0, behavior: 'smooth' });
                else if (path !== tab.href) router.push(tab.href);
              }}
            >
              <svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">
                <path d={tab.icon} />
              </svg>
              <span>{t(tab.label)}</span>
            </Link>
          );
        })}
      </nav>
      <div className="content">{children}</div>
      {aside && <aside className="aside">{aside}</aside>}
    </div>
  );
}
