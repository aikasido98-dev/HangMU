'use client';

import Link from 'next/link';
import { useTranslations } from 'next-intl';
import { useState } from 'react';

import { PostCard } from '@/components/community/post-card';
import { ProblemText } from '@/components/problem-text';
import { type FeedFilter, useFeed } from '@/lib/community';
import { premoderated, readsOnly, useSession } from '@/lib/session';

/** COMM-01 (12.5, P-E E.9.1): "Mới nhất" and "Theo dõi", a composer card, more posts as the list
 * ends, and the empty states of DEC-066 item 6. A member under 13 reads and likes but has no
 * composer (12 R39); a member of 13–15 is told everything waits for a moderator (R40). */
export default function Community() {
  const t = useTranslations('community');
  const session = useSession();
  const [filter, setFilter] = useState<FeedFilter>('latest');
  const feed = useFeed(filter);
  const posts = feed.data?.pages.flatMap((page) => page.data) ?? [];
  const empty = feed.isSuccess && posts.length === 0;
  return (
    <main className="page feed">
      <h1 className="sr-only">{t('title')}</h1>
      <div className="chips" role="tablist">
        {(['latest', 'following'] as const).map((value) => (
          <button
            key={value}
            type="button"
            role="tab"
            aria-selected={filter === value}
            className={filter === value ? 'chip on' : 'chip'}
            onClick={() => setFilter(value)}
          >
            {t(value === 'latest' ? 'feedLatest' : 'feedFollowing')}
          </button>
        ))}
      </div>
      {readsOnly(session.data) ? (
        <p className="card muted">{t('composerAgeRestricted')}</p>
      ) : (
        <Link href="/compose" className="card composer">
          {t('composerPrompt')}
          {premoderated(session.data) && <span className="muted small">{t('premodNotice')}</span>}
        </Link>
      )}
      {feed.isPending && <p className="muted">{t('loading')}</p>}
      {feed.isError && <ProblemText error={feed.error} />}
      {empty && (
        <div className="card empty">
          <p>{t(filter === 'latest' ? 'feedEmptyLatest' : 'feedEmptyFollowing')}</p>
          {filter === 'following' && (
            <button type="button" className="secondary" onClick={() => setFilter('latest')}>
              {t('seeLatest')}
            </button>
          )}
        </div>
      )}
      {posts.map((post) => (
        <PostCard key={post.id} post={post} />
      ))}
      {feed.hasNextPage && (
        <button
          type="button"
          className="secondary wide"
          disabled={feed.isFetchingNextPage}
          onClick={() => void feed.fetchNextPage()}
        >
          {t('morePosts')}
        </button>
      )}
    </main>
  );
}
