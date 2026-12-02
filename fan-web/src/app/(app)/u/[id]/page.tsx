'use client';

import { followUser, readProfile, unfollowUser } from '@hangmu/api-client/endpoints/profile/profile';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { useTranslations } from 'next-intl';
import { use, useEffect, useState } from 'react';

import { Denied } from '@/components/denied';
import { MemberPosts } from '@/components/profile/member-posts';
import { ok } from '@/lib/answer';
import { useSession } from '@/lib/session';

/** PROF-02 (11 §11.5): another member's profile as their visibility allows (11 R?; the server
 * leaves out what is private), Follow or Following, and their posts. A profile that does not show
 * answers NAV-06 (HM-NAV-008). My own goes to PROF-01. */
export default function MemberProfile({ params }: PageProps<'/u/[id]'>) {
  const { id } = use(params);
  const t = useTranslations('profile');
  const router = useRouter();
  const client = useQueryClient();
  const session = useSession();
  const [notice, setNotice] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const profile = useQuery({ queryKey: ['profile', id], queryFn: async () => ok(await readProfile(id)) });
  const mine = session.data?.user_id === id;
  useEffect(() => {
    if (mine) router.replace('/profile');
  }, [mine, router]);
  if (profile.isError) return <Denied />;
  if (!profile.data || mine) return <p className="page muted">{t('loading')}</p>;
  const member = profile.data;
  const following = member.relationship.following;

  async function toggle() {
    setBusy(true);
    setNotice(null);
    try {
      if (following) await unfollowUser(id);
      else await followUser(id);
      await client.invalidateQueries({ queryKey: ['profile', id] });
      await client.invalidateQueries({ queryKey: ['feed'] });
    } catch {
      setNotice(t('cannotFollow'));
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="page">
      <section className="card">
        <p className="row">
          <span className="avatar big" aria-hidden="true">
            {member.nickname.slice(0, 1).toUpperCase()}
          </span>
          <strong className="nickname">@{member.nickname}</strong>
        </p>
        {member.bio && <p className="body">{member.bio}</p>}
        {member.fan_since_year && <p className="muted">{t('fanSince', { year: member.fan_since_year })}</p>}
        {member.follow_lists_visible && (
          <p className="row muted">
            <Link href={`/u/${id}/followers`}>
              {t('followersCount', { count: member.counts.followers })}
            </Link>
            <Link href={`/u/${id}/following`}>
              {t('followingCount', { count: member.counts.following })}
            </Link>
          </p>
        )}
        <button type="button" className={following ? 'secondary' : ''} disabled={busy} onClick={toggle}>
          {t(following ? 'followingLabel' : 'follow')}
        </button>
        {notice && <p className="muted small">{notice}</p>}
      </section>
      <MemberPosts userId={id} />
    </main>
  );
}
