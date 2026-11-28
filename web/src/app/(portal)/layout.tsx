'use client';

import { useReadStaffMe } from '@hangmu/api-client/endpoints/admin/admin';
import { useTranslations } from 'next-intl';
import type { ReactNode } from 'react';

import { ProblemNotice } from '@/components/problem-notice';
import { StaffBar } from '@/components/staff-bar';
import { ok } from '@/lib/answer';

/** Every screen after sign-in: the staff bar over the screen (19.5). */
export default function PortalLayout({ children }: { children: ReactNode }) {
  const t = useTranslations('portal');
  const me = useReadStaffMe();
  if (me.isPending) {
    return (
      <main aria-busy="true">
        <div className="skeleton">{t('loading')}</div>
      </main>
    );
  }
  if (me.isError) {
    return (
      <main>
        <ProblemNotice error={me.error} onRetry={() => void me.refetch()} />
      </main>
    );
  }
  return (
    <>
      <StaffBar me={ok(me.data)} />
      {children}
    </>
  );
}
