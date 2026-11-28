'use client';

import { useReadStaffMe } from '@hangmu/api-client/endpoints/admin/admin';
import { useTranslations } from 'next-intl';

import { ok } from '@/lib/answer';

/** The portal's first screen. ADM-02 and its blocks come with slice 03c (DEC-067 item 11). */
export default function Home() {
  const t = useTranslations('portal');
  const me = useReadStaffMe();
  if (!me.data) return null;
  return (
    <main>
      <h1>{t('welcome', { name: ok(me.data).staff.display_name })}</h1>
    </main>
  );
}
