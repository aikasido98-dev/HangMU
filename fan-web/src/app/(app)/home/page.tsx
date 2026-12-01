'use client';

import Link from 'next/link';
import { useTranslations } from 'next-intl';

import { PostCard } from '@/components/community/post-card';
import { ProblemText } from '@/components/problem-text';
import { useClientValue } from '@/lib/client-config';
import { useLatestPosts } from '@/lib/community';

/** Home (P-E E.2): the blocks whose data exists, no placeholder (DEC-064 item 14). For now the
 * community block "Bài mới trong cộng đồng" (DEC-066 item 7); Match and Predictions join with
 * their slices. */
export default function Home() {
  const t = useTranslations('community');
  const count = useClientValue('home.highlights.count');
  const latest = useLatestPosts(count);
  const posts = latest.data?.data ?? [];
  return (
    <main className="page">
      <section aria-labelledby="latest-posts">
        <h2 id="latest-posts">{t('homeLatestPosts')}</h2>
        {latest.isPending && <p className="muted">{t('loading')}</p>}
        {latest.isError && <ProblemText error={latest.error} />}
        {latest.isSuccess && posts.length === 0 && (
          <p className="card muted">{t('homeEmpty')}</p>
        )}
        {posts.map((post) => (
          <PostCard key={post.id} post={post} />
        ))}
        <Link href="/community" className="button secondary wide">
          {t('morePosts')}
        </Link>
      </section>
    </main>
  );
}
