'use client';

import { useReadMe } from '@hangmu/api-client/endpoints/profile/profile';
import Link from 'next/link';
import { useTranslations } from 'next-intl';

import { MemberPosts } from '@/components/profile/member-posts';
import { ProblemText } from '@/components/problem-text';
import { ok } from '@/lib/answer';

/** PROF-01 (11 §11.5): my nickname, what I wrote about myself, the counts of my published posts
 * and of follows (each list opens PROF-04), my posts with their status for me, and the ways to
 * PROF-03 and to the settings. */
export default function MyProfile() {
  const t = useTranslations('profile');
  const me = useReadMe();
  if (me.isError) return <ProblemText error={me.error} />;
  if (!me.data) return <p className="page muted">{t('loading')}</p>;
  const profile = ok(me.data);
  const counts = profile.counts;
  return (
    <main className="page">
      <section className="card">
        <p className="row">
          <span className="avatar big" aria-hidden="true">
            {(profile.nickname ?? '?').slice(0, 1).toUpperCase()}
          </span>
          <strong className="nickname">@{profile.nickname}</strong>
        </p>
        {profile.bio && <p className="body">{profile.bio}</p>}
        {profile.fan_since_year && <p className="muted">{t('fanSince', { year: profile.fan_since_year })}</p>}
        {counts && (
          <p className="row muted">
            <span>{t('postsCount', { count: counts.posts })}</span>
            <Link href={`/u/${profile.id}/followers`}>
              {t('followersCount', { count: counts.followers })}
            </Link>
            <Link href={`/u/${profile.id}/following`}>
              {t('followingCount', { count: counts.following })}
            </Link>
          </p>
        )}
        <p className="row">
          <Link href="/profile/edit" className="button">
            {t('editProfile')}
          </Link>
          <Link href="/settings" className="button secondary">
            {t('settingsTitle')}
          </Link>
        </p>
      </section>
      {profile.id && <MemberPosts userId={profile.id} />}
    </main>
  );
}
