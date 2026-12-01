'use client';

import { listMemberPosts } from '@hangmu/api-client/endpoints/community/community';
import { useInfiniteQuery } from '@tanstack/react-query';
import { useTranslations } from 'next-intl';

import { PostCard } from '@/components/community/post-card';
import { ProblemText } from '@/components/problem-text';
import { ok } from '@/lib/answer';

/** The posts of a member on PROF-01 and PROF-02 (DEC-066 item 12): what the viewer may see, page
 * by page; the author also sees their waiting and refused posts with their status. */
export function MemberPosts({ userId }: { userId: string }) {
  const t = useTranslations('profile');
  const posts = useInfiniteQuery({
    queryKey: ['member-posts', userId],
    initialPageParam: null as string | null,
    queryFn: async ({ pageParam }) =>
      ok(await listMemberPosts(userId, pageParam ? { cursor: pageParam } : undefined)),
    getNextPageParam: (page) => (page.has_more ? page.next_cursor : null),
  });
  const list = posts.data?.pages.flatMap((page) => page.data) ?? [];
  return (
    <section aria-labelledby="member-posts">
      <h2 id="member-posts">{t('postsTitle')}</h2>
      {posts.isError && <ProblemText error={posts.error} />}
      {posts.isSuccess && list.length === 0 && <p className="muted">{t('noPosts')}</p>}
      {list.map((post) => (
        <PostCard key={post.id} post={post} />
      ))}
      {posts.hasNextPage && (
        <button type="button" className="secondary wide" onClick={() => void posts.fetchNextPage()}>
          {t('morePosts')}
        </button>
      )}
    </section>
  );
}
