import type { ReactNode } from 'react';

/** The frame of the sign-in and onboarding screens: the whole width on a phone, a centred card
 * on a computer (ADR-013 item 4). No tab bar during onboarding (HM-NAV-001). */
export function AuthFrame({ title, children }: { title?: string; children: ReactNode }) {
  return (
    <main className="page auth">
      <section className="card">
        {title && <h1>{title}</h1>}
        {children}
      </section>
    </main>
  );
}
