'use client';

import { listLikers } from '@hangmu/api-client/endpoints/community/community';
import { useTranslations } from 'next-intl';
import { use } from 'react';

import { Denied } from '@/components/denied';
import { MemberList } from '@/components/profile/member-list';
import { ok } from '@/lib/answer';

/** Who liked a post or a comment (HM-COMM-121), newest first. The API leaves out members whose
 * profile is hidden from the viewer, while the count on the card stays the same for everyone
 * (12 R9). */
export default function Likers({ params }: PageProps<'/likes/[type]/[id]'>) {
  const { type, id } = use(params);
  const t = useTranslations('community');
  if (type !== 'post' && type !== 'comment') return <Denied />;
  return (
    <MemberList
      queryKey={['likers', type, id]}
      read={async (cursor) => ok(await listLikers(type, id, cursor ? { cursor } : undefined))}
      header={<h1>{t('likers')}</h1>}
      empty={t('noLikers')}
    />
  );
}
