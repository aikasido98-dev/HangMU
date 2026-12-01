'use client';

import { listComments, readPost } from '@hangmu/api-client/endpoints/community/community';
import { useInfiniteQuery, useQuery } from '@tanstack/react-query';
import { useTranslations } from 'next-intl';
import { use } from 'react';

import { CommentComposer } from '@/components/community/comment-composer';
import { CommentTile } from '@/components/community/comment-tile';
import { PostCard } from '@/components/community/post-card';
import { Denied } from '@/components/denied';
import { ProblemText } from '@/components/problem-text';
import { ok } from '@/lib/answer';

/** COMM-03 (12.5): the post, its comments page by page with their tombstones, and the composer
 * unless comments are locked. A post that does not show answers NAV-06 (HM-NAV-008, R33). */
export default function PostPage({ params }: PageProps<'/post/[id]'>) {
  const { id } = use(params);
  const t = useTranslations('community');
  const post = useQuery({ queryKey: ['post', id], queryFn: async () => ok(await readPost(id)) });
  const comments = useInfiniteQuery({
    queryKey: ['comments', id],
    initialPageParam: null as string | null,
    queryFn: async ({ pageParam }) =>
      ok(await listComments(id, pageParam ? { cursor: pageParam } : undefined)),
    getNextPageParam: (page) => (page.has_more ? page.next_cursor : null),
  });
  if (post.isError) return <Denied />;
  if (!post.data) return <p className="page muted">{t('loading')}</p>;
  const list = comments.data?.pages.flatMap((page) => page.data) ?? [];
  return (
    <main className="page">
      <PostCard post={post.data} full />
      <section className="card" aria-label={t('commentsTitle')}>
        {comments.isError && <ProblemText error={comments.error} />}
        {comments.isSuccess && list.length === 0 && <p className="muted">{t('noComments')}</p>}
        {list.map((comment) => (
          <CommentTile key={comment.id} comment={comment} />
        ))}
        {comments.hasNextPage && (
          <button type="button" className="secondary" onClick={() => void comments.fetchNextPage()}>
            {t('moreComments')}
          </button>
        )}
        {post.data.comments_locked ? (
          <p className="muted">{t('commentsLocked')}</p>
        ) : (
          <CommentComposer postId={id} />
        )}
      </section>
    </main>
  );
}
