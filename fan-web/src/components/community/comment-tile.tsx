'use client';

import {
  deleteComment,
  likeTarget,
  unlikeTarget,
} from '@hangmu/api-client/endpoints/community/community';
import type { Comment } from '@hangmu/api-client/model/index';
import { useQueryClient } from '@tanstack/react-query';
import Link from 'next/link';
import { useTranslations } from 'next-intl';
import { useState } from 'react';

import { ok } from '@/lib/answer';
import { useClientValue } from '@/lib/client-config';
import { canDelete, canEdit } from '@/lib/rules';
import { useSession } from '@/lib/session';
import { ago } from '@/lib/time';

import { CommentEditor } from './comment-editor';
import { LinkedText } from './linked-text';

const TOMBSTONES = {
  deleted: 'commentDeleted',
  removed: 'commentRemoved',
  unavailable: 'commentUnavailable',
} as const;

/** A comment of COMM-03 or a reply of COMM-04 (12.5): a tombstone keeps its place with
 * "Bình luận đã bị xóa" or "Nội dung đã bị gỡ…", a comment hidden from a minor reads "Nội dung đã
 * ẩn" (12 R44); a top-level comment leads to its replies, and a liked one to who liked it
 * (HM-COMM-121). Its author may edit it within comm.edit.window_minutes (HM-COMM-103) and delete
 * it after a confirmation that says what follows. */
export function CommentTile({ comment }: { comment: Comment }) {
  const t = useTranslations('community');
  const client = useQueryClient();
  const session = useSession();
  const [like, setLike] = useState<{ liked: boolean; count: number } | null>(null);
  const [asking, setAsking] = useState(false);
  const [notice, setNotice] = useState<string | null>(null);
  const [editing, setEditing] = useState(false);
  const [conflicts, setConflicts] = useState(0);
  const editWindow = useClientValue('comm.edit.window_minutes');
  if (comment.kind === 'tombstone') {
    return <p className="comment muted">{t(TOMBSTONES[comment.tombstone ?? 'unavailable'])}</p>;
  }
  if (comment.kind === 'hidden_for_minor' || !comment.author) {
    return <p className="comment muted">{t('hiddenForMinor')}</p>;
  }
  const mine = session.data?.user_id === comment.author.id;
  const liked = like?.liked ?? comment.liked ?? false;
  const count = like?.count ?? comment.reaction_count ?? 0;
  const shown = ago(comment.created_at);
  const top = comment.parent_comment_id === null;

  async function toggle() {
    setLike({ liked: !liked, count: count + (liked ? -1 : 1) });
    try {
      const answer = liked
        ? await unlikeTarget('comment', comment.id)
        : await likeTarget('comment', comment.id, {});
      const state = ok(answer);
      setLike({ liked: state.liked, count: state.reaction_count });
    } catch {
      setLike({ liked, count });
      setNotice(t('cannotLike'));
    }
  }

  async function remove() {
    setAsking(false);
    try {
      await deleteComment(comment.id);
      await client.invalidateQueries({ queryKey: ['comments'] });
      await client.invalidateQueries({ queryKey: ['post'] });
    } catch {
      setNotice(t('notSaved'));
    }
  }

  return (
    <div className="comment">
      <p className="post-head">
        <Link href={`/u/${comment.author.id}`} className="author">
          <strong>{comment.author.nickname}</strong>
        </Link>
        <span className="muted small">
          {shown.key === 'date' ? shown.text : t(shown.key, { n: 'n' in shown ? shown.n : 0 })}
          {comment.edited_at && ` · ${t('edited')}`}
        </span>
      </p>
      {mine && comment.status === 'pending_moderation' && (
        <p className="muted small">{t('commentWaits')}</p>
      )}
      {editing ? (
        <CommentEditor
          key={conflicts}
          comment={comment}
          conflict={conflicts > 0}
          onConflict={async () => {
            await client.invalidateQueries({ queryKey: ['comments'] });
            setConflicts((count) => count + 1);
          }}
          onClose={() => {
            setEditing(false);
            setConflicts(0);
          }}
        />
      ) : (
        <LinkedText text={comment.body ?? ''} />
      )}
      <p className="post-actions">
        <button type="button" className={liked ? 'action on' : 'action'} aria-pressed={liked} aria-label={t('like')} onClick={toggle}>
          ♥ {count}
        </button>
        {top && (
          <Link href={`/post/${comment.post_id}/c/${comment.id}`} className="action">
            {comment.reply_count > 0 ? t('seeReplies', { n: comment.reply_count }) : t('reply')}
          </Link>
        )}
        {count > 0 && (
          <Link href={`/likes/comment/${comment.id}`} className="action">
            {t('likers')}
          </Link>
        )}
        {mine && !editing && canEdit(comment.created_at, comment.status ?? 'published', editWindow) && (
          <button type="button" className="action" onClick={() => setEditing(true)}>
            {t('edit')}
          </button>
        )}
        {mine && canDelete(comment.status ?? 'published') && (
          <button type="button" className="action" onClick={() => setAsking(true)}>
            {t('delete')}
          </button>
        )}
      </p>
      {notice && <p className="muted small">{notice}</p>}
      {asking && (
        <dialog open className="sheet" aria-label={t('deleteCommentQuestion')}>
          <p>
            <strong>{t('deleteCommentQuestion')}</strong>
          </p>
          <p>{t('deleteCommentEffect')}</p>
          <p className="row">
            <button type="button" className="secondary" onClick={() => setAsking(false)}>
              {t('cancel')}
            </button>
            <button type="button" onClick={remove}>
              {t('delete')}
            </button>
          </p>
        </dialog>
      )}
    </div>
  );
}
