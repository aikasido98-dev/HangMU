'use client';

import {
  followUser,
  getReadMeQueryKey,
  listFollowers,
  listFollowing,
  unfollowUser,
} from '@hangmu/api-client/endpoints/profile/profile';
import type { MemberSummary } from '@hangmu/api-client/model/memberSummary';
import { useInfiniteQuery, useQueryClient } from '@tanstack/react-query';
import Link from 'next/link';
import { useTranslations } from 'next-intl';
import { useState } from 'react';

import { Denied } from '@/components/denied';
import { ok } from '@/lib/answer';
import { useSession } from '@/lib/session';

export type FollowSide = 'followers' | 'following';

/** PROF-04 (11 §11.5, P-E E.3): who follows a member and whom they follow, in two tabs, page by
 * page, newest first (HM-PROF-203). A list the viewer may not see answers like a missing one
 * (NAV-06, HM-NAV-008). Each row opens the member and carries their Follow button; mine has none. */
export function FollowList({ userId, side }: { userId: string; side: FollowSide }) {
  const t = useTranslations('follows');
  const session = useSession();
  const list = useInfiniteQuery({
    queryKey: ['follows', side, userId],
    initialPageParam: null as string | null,
    queryFn: async ({ pageParam }) => {
      const params = pageParam ? { cursor: pageParam } : undefined;
      const read = side === 'followers' ? listFollowers : listFollowing;
      return ok(await read(userId, params));
    },
    getNextPageParam: (page) => (page.has_more ? page.next_cursor : null),
  });
  if (list.isError) return <Denied />;
  const rows = list.data?.pages.flatMap((page) => page.data) ?? [];
  return (
    <main className="page">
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
      {!list.data && <p className="muted">{t('loading')}</p>}
      {list.isSuccess && rows.length === 0 && <p className="muted">{t('empty')}</p>}
      {rows.length > 0 && (
        <ul className="card list">
          {rows.map((member) => (
            <MemberRow key={member.id} member={member} mine={member.id === session.data?.user_id} />
          ))}
        </ul>
      )}
      {list.hasNextPage && (
        <button type="button" className="secondary wide" onClick={() => void list.fetchNextPage()}>
          {t('more')}
        </button>
      )}
    </main>
  );
}

function MemberRow({ member, mine }: { member: MemberSummary; mine: boolean }) {
  const t = useTranslations('profile');
  const client = useQueryClient();
  const [following, setFollowing] = useState(member.following);
  const [busy, setBusy] = useState(false);
  const [refused, setRefused] = useState(false);

  async function toggle() {
    setBusy(true);
    setRefused(false);
    try {
      if (following) await unfollowUser(member.id);
      else await followUser(member.id);
      setFollowing(!following);
      await Promise.all([
        client.invalidateQueries({ queryKey: ['profile', member.id] }),
        client.invalidateQueries({ queryKey: getReadMeQueryKey() }),
        client.invalidateQueries({ queryKey: ['feed'] }),
      ]);
    } catch {
      setRefused(true); // the age rules of 22.5 may forbid it; the server decides
    } finally {
      setBusy(false);
    }
  }

  return (
    <li className="row spread">
      <Link href={`/u/${member.id}`} className="row">
        <span className="avatar" aria-hidden="true">
          {member.nickname.slice(0, 1).toUpperCase()}
        </span>
        <strong>@{member.nickname}</strong>
      </Link>
      {!mine && (
        <button type="button" className={following ? 'secondary' : ''} disabled={busy} onClick={toggle}>
          {t(following ? 'followingLabel' : 'follow')}
        </button>
      )}
      {refused && <span className="error small">{t('cannotFollow')}</span>}
    </li>
  );
}
