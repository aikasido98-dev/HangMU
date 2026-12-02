'use client';

import {
  deletePost,
  likeTarget,
  unlikeTarget,
} from '@hangmu/api-client/endpoints/community/community';
import type { Post } from '@hangmu/api-client/model/index';
import { useQueryClient } from '@tanstack/react-query';
import Link from 'next/link';
import { useTranslations } from 'next-intl';
import { useState } from 'react';

import { ok } from '@/lib/answer';
import { useClientValue } from '@/lib/client-config';
import { refreshAfterWrite } from '@/lib/community';
import { canDelete, canEdit } from '@/lib/rules';
import { readsOnly, useSession } from '@/lib/session';
import { ago } from '@/lib/time';

import { LinkedText } from './linked-text';

const STATUS_LABELS: Record<string, string> = {
  pending_moderation: 'statusPending',
  rejected: 'statusRejected',
  hidden: 'statusHidden',
  removed: 'statusRemoved',
};

/** The card of a post in COMM-01, PROF-01, PROF-02 and Home, and the post of COMM-03 when `full`
 * (12.5, P-E E.9.1). A like turns at once and goes back if the server refuses (HM-UX-003). Share
 * only for a published post (R33): the Web Share sheet, or the link copied (CR-295 §4). Its
 * author gets "Sửa" within the window and "Xóa" after a confirmation that says what follows. */
export function PostCard({ post, full = false }: { post: Post; full?: boolean }) {
  const t = useTranslations('community');
  const client = useQueryClient();
  const session = useSession();
  const editWindow = useClientValue('comm.edit.window_minutes');
  const lines = useClientValue('ui.feed.card.collapsed_lines');
  const [like, setLike] = useState<{ liked: boolean; count: number } | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [asking, setAsking] = useState(false);
  const mine = session.data?.user_id === post.author.id;
  const liked = like?.liked ?? post.liked;
  const count = like?.count ?? post.reaction_count;
  const published = post.status === 'published';
  const at = post.published_at ?? post.created_at;
  const shown = at ? ago(at) : null;

  async function toggle() {
    setLike({ liked: !liked, count: count + (liked ? -1 : 1) });
    try {
      const answer = liked
        ? await unlikeTarget('post', post.id)
        : await likeTarget('post', post.id, {});
      const state = ok(answer);
      setLike({ liked: state.liked, count: state.reaction_count });
    } catch {
      setLike({ liked, count });
      setNotice(t('cannotLike'));
    }
  }

  async function share() {
    const url = `${location.origin}/post/${post.id}`;
    if (navigator.share) {
      await navigator.share({ url }).catch(() => undefined);
      return;
    }
    await navigator.clipboard.writeText(url);
    setNotice(t('linkCopied'));
  }

  async function remove() {
    setAsking(false);
    try {
      await deletePost(post.id);
      setNotice(t('postDeleted'));
      await refreshAfterWrite(client);
    } catch {
      setNotice(t('notSaved'));
    }
  }

  const editable =
    mine && !readsOnly(session.data) && canEdit(post.created_at, post.status, editWindow);
  const label = mine ? STATUS_LABELS[post.status] : undefined;
  return (
    <article className="post card">
      <header className="post-head">
        <Link href={`/u/${post.author.id}`} className="author">
          <span className="avatar" aria-hidden="true">
            {post.author.nickname.slice(0, 1).toUpperCase()}
          </span>
          <strong>{post.author.nickname}</strong>
        </Link>
        {shown && (
          <Link href={`/post/${post.id}`} className="muted small">
            {shown.key === 'date' ? shown.text : t(shown.key, { n: 'n' in shown ? shown.n : 0 })}
          </Link>
        )}
        {post.edited_at && <span className="muted small">{t('edited')}</span>}
      </header>
      {label && <span className="chip">{t(label)}</span>}
      {mine && post.status === 'pending_moderation' && (
        <p className="muted small">{t('postWaits')}</p>
      )}
      {post.audience_restriction === 'adults_only' && (
        <p className="muted small">{t('adultsOnly')}</p>
      )}
      <LinkedText text={post.body} lines={full ? undefined : lines} />
      <footer className="post-actions">
        <button
          type="button"
          className={liked ? 'action on' : 'action'}
          aria-pressed={liked}
          aria-label={t('like')}
          onClick={toggle}
        >
          ♥ {count}
        </button>
        {!full && (
          <Link href={`/post/${post.id}`} className="action">
            💬 {post.comment_count}
          </Link>
        )}
        {published && (
          <button type="button" className="action" onClick={share}>
            {t('share')}
          </button>
        )}
        {full && count > 0 && (
          <Link href={`/likes/post/${post.id}`} className="action">
            {t('likers')}
          </Link>
        )}
        {editable && (
          <Link href={`/post/${post.id}/edit`} className="action">
            {t('edit')}
          </Link>
        )}
        {mine && canDelete(post.status) && (
          <button type="button" className="action" onClick={() => setAsking(true)}>
            {t('delete')}
          </button>
        )}
      </footer>
      {notice && (
        <p role="status" className="muted small">
          {notice}
        </p>
      )}
      {asking && (
        <dialog open className="sheet" aria-label={t('deletePostQuestion')}>
          <p>
            <strong>{t('deletePostQuestion')}</strong>
          </p>
          <p>{t('deletePostEffect')}</p>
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
    </article>
  );
}
