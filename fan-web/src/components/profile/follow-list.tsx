'use client';

import { listFollowers, listFollowing } from '@hangmu/api-client/endpoints/profile/profile';
import Link from 'next/link';
import { useTranslations } from 'next-intl';

import { ok } from '@/lib/answer';

import { MemberList } from './member-list';

export type FollowSide = 'followers' | 'following';

/** PROF-04 (11 §11.5, P-E E.3): who follows a member and whom they follow, in two tabs, page by
 * page, newest first (HM-PROF-203). */
export function FollowList({ userId, side }: { userId: string; side: FollowSide }) {
  const t = useTranslations('follows');
  const read = side === 'followers' ? listFollowers : listFollowing;
  const tabs = (
    <nav className="chips" aria-label={t('title')}>
      {(['followers', 'following'] as const).map((tab) => (
        <Link
          key={tab}
          href={`/u/${userId}/${tab}`}
          className={tab === side ? 'chip on' : 'chip'}
          aria-current={tab === side ? 'page' : undefined}
        >
          {t(tab)}
        </Link>
      ))}
    </nav>
  );
  return (
    <MemberList
      queryKey={['follows', side, userId]}
      read={async (cursor) => ok(await read(userId, cursor ? { cursor } : undefined))}
      header={tabs}
      empty={t('empty')}
    />
  );
}
