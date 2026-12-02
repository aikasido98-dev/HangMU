'use client';

import {
  followUser,
  getReadMeQueryKey,
  unfollowUser,
} from '@hangmu/api-client/endpoints/profile/profile';
import type { MemberPage } from '@hangmu/api-client/model/memberPage';
import type { MemberSummary } from '@hangmu/api-client/model/memberSummary';
import { useInfiniteQuery, useQueryClient } from '@tanstack/react-query';
import Link from 'next/link';
import { useTranslations } from 'next-intl';
import { type ReactNode, useState } from 'react';

import { Denied } from '@/components/denied';
import { useSession } from '@/lib/session';

/** A list of members page by page (MemberPage of the API): who follows whom (PROF-04) and who
 * liked a post or a comment (HM-COMM-121). A list the viewer may not see answers like missing
 * content (NAV-06, HM-NAV-008). Each row opens the member and carries their Follow button; mine
 * has none. */
export function MemberList(props: {
  queryKey: readonly unknown[];
  read: (cursor: string | null) => Promise<MemberPage>;
  header: ReactNode;
  empty: string;
}) {
  const t = useTranslations('follows');
  const session = useSession();
  const list = useInfiniteQuery({
    queryKey: props.queryKey,
    initialPageParam: null as string | null,
    queryFn: ({ pageParam }) => props.read(pageParam),
    getNextPageParam: (page) => (page.has_more ? page.next_cursor : null),
  });
  if (list.isError) return <Denied />;
  const rows = list.data?.pages.flatMap((page) => page.data) ?? [];
  return (
    <main className="page">
      {props.header}
      {!list.data && <p className="muted">{t('loading')}</p>}
      {list.isSuccess && rows.length === 0 && <p className="muted">{props.empty}</p>}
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
