'use client';

import { ApiError } from '@hangmu/api-fetch';
import { createComment } from '@hangmu/api-client/endpoints/community/community';
import { useQueryClient } from '@tanstack/react-query';
import { useTranslations } from 'next-intl';
import { useEffect, useRef, useState } from 'react';

import { ProblemText } from '@/components/problem-text';
import { useClientValue } from '@/lib/client-config';
import { type Draft, dropDraft, keyFor, type Mention, readDraft, saveDraft, settles } from '@/lib/drafts';
import { isBlank, lengthOf } from '@/lib/rules';
import { premoderated, readsOnly, useSession } from '@/lib/session';

interface Props {
  postId: string;
  /** The top-level comment a reply answers (COMM-04). */
  parentId?: string;
  /** "@name " of the person replied to, picked as a mention (DEC-066 item 5). */
  replyTo?: Mention;
}

const SAVE_AFTER_MS = 500;

/** The composer of COMM-03 and COMM-04 (12.5): the draft stays on this browser per target
 * (HM-COMM-109) with the key of a send that has no final answer (DEC-066 item 1); the counter
 * shows in the last 10% of comm.comment.max_chars; the field is locked while sending, so nothing
 * typed meanwhile is lost (a lesson of the app review). */
export function CommentComposer({ postId, parentId, replyTo }: Props) {
  const t = useTranslations('community');
  const client = useQueryClient();
  const session = useSession();
  const max = useClientValue('comm.comment.max_chars');
  const person = session.data?.user_id;
  const slot = parentId ? `reply:${parentId}` : `comment:${postId}`;
  const [draft, setDraft] = useState<Draft | null>(null);
  const [problem, setProblem] = useState<unknown>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [sending, setSending] = useState(false);
  const loaded = useRef(false);

  useEffect(() => {
    if (!person || loaded.current) return;
    loaded.current = true;
    void readDraft(person, slot).then((kept) => {
      const prefill = replyTo ? { body: `@${replyTo.nickname} `, mentions: [replyTo] } : null;
      setDraft(kept ?? { body: prefill?.body ?? '', mentions: prefill?.mentions ?? [], sentKey: null });
    });
  }, [person, slot, replyTo]);

  useEffect(() => {
    if (!person || !draft) return;
    const timer = setTimeout(() => void saveDraft(person, slot, draft), SAVE_AFTER_MS);
    return () => clearTimeout(timer);
  }, [person, slot, draft]);

  if (readsOnly(session.data) || !draft || max === undefined || !person) return null;
  const length = lengthOf(draft.body);
  const tooLong = length > max;

  async function send() {
    if (!draft || !person) return;
    const key = keyFor(draft);
    const sent = { ...draft, sentKey: key };
    await saveDraft(person, slot, sent);
    setSending(true);
    setProblem(null);
    setNotice(null);
    try {
      const mentioned = draft.mentions.filter((m) => draft.body.includes(`@${m.nickname}`));
      const body = {
        body: draft.body.normalize('NFC'),
        ...(parentId ? { parent_comment_id: parentId } : {}),
        mention_user_ids: mentioned.map((m) => m.id),
      };
      await createComment(postId, body, { headers: { 'Idempotency-Key': key } });
      await dropDraft(person, slot);
      setDraft({ body: replyTo ? `@${replyTo.nickname} ` : '', mentions: replyTo ? [replyTo] : [], sentKey: null });
      await client.invalidateQueries({ queryKey: ['comments'] });
      await client.invalidateQueries({ queryKey: ['post'] });
      if (premoderated(session.data)) setNotice(t('commentWaits'));
    } catch (error) {
      const status = error instanceof ApiError ? error.status : null;
      const reused = error instanceof ApiError && error.code === 'IDEMPOTENCY_KEY_REUSED';
      setDraft({ ...sent, sentKey: settles(status) || reused ? null : key });
      if (reused) setNotice(t('sentBefore'));
      else setProblem(error);
    } finally {
      setSending(false);
    }
  }

  return (
    <form
      className="composer-form"
      onSubmit={(event) => {
        event.preventDefault();
        void send();
      }}
    >
      {premoderated(session.data) && <p className="muted small">{t('premodNotice')}</p>}
      <textarea
        name="comment"
        aria-label={t(parentId ? 'writeReply' : 'writeComment')}
        placeholder={t(parentId ? 'writeReply' : 'writeComment')}
        value={draft.body}
        disabled={sending}
        onChange={(event) => setDraft({ ...draft, body: event.target.value })}
      />
      {length >= max * 0.9 && (
        <span className={tooLong ? 'error small' : 'muted small'}>{`${length}/${max}`}</span>
      )}
      <ProblemText error={problem} />
      {notice && <p className="muted small">{notice}</p>}
      <button type="submit" disabled={sending || tooLong || isBlank(draft.body)}>
        {t('send')}
      </button>
    </form>
  );
}
