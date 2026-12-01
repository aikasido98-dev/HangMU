'use client';

import { listReplies } from '@hangmu/api-client/endpoints/community/community';
import { useInfiniteQuery } from '@tanstack/react-query';
import Link from 'next/link';
import { useTranslations } from 'next-intl';
import { use } from 'react';

import { CommentComposer } from '@/components/community/comment-composer';
import { CommentTile } from '@/components/community/comment-tile';
import { Denied } from '@/components/denied';
import { ok } from '@/lib/answer';

/** COMM-04 (12.5): a top-level comment and its replies; the composer starts with "@name " of
 * the person replied to, picked as a mention (DEC-066 item 5). No composer under a tombstone or
 * a comment that waits. The head is read with the replies, so an edit or a delete shows at once
 * (a lesson of the app review). */
export default function Replies({ params }: PageProps<'/post/[id]/c/[commentId]'>) {
  const { id, commentId } = use(params);
  const t = useTranslations('community');
  const replies = useInfiniteQuery({
    queryKey: ['comments', id, commentId],
    initialPageParam: null as string | null,
    queryFn: async ({ pageParam }) =>
      ok(await listReplies(commentId, pageParam ? { cursor: pageParam } : undefined)),
    getNextPageParam: (page) => (page.has_more ? page.next_cursor : null),
  });
  if (replies.isError) return <Denied />;
  const pages = replies.data?.pages ?? [];
  const first = pages[0];
  if (!first) return <p className="page muted">{t('loading')}</p>;
  const parent = first.parent;
  const list = pages.flatMap((page) => page.data);
  const open = parent.kind === 'comment' && parent.status === 'published' && parent.author;
  return (
    <main className="page">
      <p>
        <Link href={`/post/${id}`}>{t('backToPost')}</Link>
      </p>
      <section className="card">
        <CommentTile comment={parent} />
        <div className="replies">
          {list.map((reply) => (
            <CommentTile key={reply.id} comment={reply} />
          ))}
        </div>
        {replies.hasNextPage && (
          <button type="button" className="secondary" onClick={() => void replies.fetchNextPage()}>
            {t('moreComments')}
          </button>
        )}
        {open && (
          <CommentComposer
            postId={id}
            parentId={commentId}
            replyTo={{ nickname: parent.author!.nickname, id: parent.author!.id }}
          />
        )}
      </section>
    </main>
  );
}
