'use client';

import { ApiError } from '@hangmu/api-fetch';
import { createPost, editPost, readPost } from '@hangmu/api-client/endpoints/community/community';
import { useQueryClient } from '@tanstack/react-query';
import { useRouter } from 'next/navigation';
import { useTranslations } from 'next-intl';
import { useEffect, useRef, useState } from 'react';

import { ProblemText } from '@/components/problem-text';
import { ok } from '@/lib/answer';
import { useClientValue } from '@/lib/client-config';
import { refreshAfterWrite } from '@/lib/community';
import { type Draft, dropDraft, keyFor, readDraft, saveDraft, settles } from '@/lib/drafts';
import { isBlank, lengthOf } from '@/lib/rules';
import { premoderated, readsOnly, useSession } from '@/lib/session';

import { insertMention, MentionSuggestions, typedMention } from './mention-suggestions';

const EMPTY: Draft = { body: '', mentions: [], sentKey: null };

/** COMM-02 (12.5): write or edit a post. The draft stays on this browser (HM-COMM-109) and
 * comes back with "Tiếp tục bản nháp?"; leaving with text asks "Bỏ bản nháp?" (HM-NAV-003, also
 * when the tab closes); "@" offers members to mention (R7); the counter shows in the last 10% of
 * comm.post.max_chars. An edit sends If-Match and reloads when the post changed elsewhere. */
export function PostEditor({ postId }: { postId?: string }) {
  const t = useTranslations('community');
  const router = useRouter();
  const client = useQueryClient();
  const session = useSession();
  const max = useClientValue('comm.post.max_chars');
  const person = session.data?.user_id;
  const slot = postId ? `post:edit:${postId}` : 'post:new';
  const [draft, setDraft] = useState<Draft | null>(null);
  const [version, setVersion] = useState<number | null>(null);
  const [asking, setAsking] = useState<'resume' | 'discard' | null>(null);
  const [caret, setCaret] = useState(0);
  const [problem, setProblem] = useState<unknown>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const started = useRef(false);

  async function loadPost(id: string) {
    const post = ok(await readPost(id));
    setVersion(post.version ?? null);
    return post.body;
  }

  useEffect(() => {
    if (!person || started.current) return;
    started.current = true;
    void (async () => {
      const kept = await readDraft(person, slot);
      if (postId) {
        const body = await loadPost(postId);
        setDraft(kept ?? { ...EMPTY, body });
      } else {
        setDraft(kept ?? EMPTY);
        if (kept && !isBlank(kept.body)) setAsking('resume');
      }
    })().catch(setProblem);
  }, [person, slot, postId]);

  useEffect(() => {
    if (!person || !draft || asking === 'resume') return;
    const timer = setTimeout(() => void saveDraft(person, slot, draft), 500);
    return () => clearTimeout(timer);
  }, [person, slot, draft, asking]);

  useEffect(() => {
    const warn = (event: BeforeUnloadEvent) => {
      if (draft && !isBlank(draft.body) && !busy) event.preventDefault();
    };
    window.addEventListener('beforeunload', warn);
    return () => window.removeEventListener('beforeunload', warn);
  }, [draft, busy]);

  if (readsOnly(session.data)) return <p className="card muted">{t('composerAgeRestricted')}</p>;
  if (!draft || max === undefined || !person) return <p className="muted">{t('loading')}</p>;
  const length = lengthOf(draft.body);
  const query = typedMention(draft.body, caret);

  async function submit() {
    if (!draft || !person) return;
    const key = keyFor(draft);
    const sent = { ...draft, sentKey: key };
    await saveDraft(person, slot, sent);
    setBusy(true);
    setProblem(null);
    setNotice(null);
    const mentioned = draft.mentions.filter((m) => draft.body.includes(`@${m.nickname}`));
    const body = { body: draft.body.normalize('NFC'), mention_user_ids: mentioned.map((m) => m.id) };
    try {
      const done = postId
        ? ok(await editPost(postId, body, { headers: { 'If-Match': `"v${version}"` } }))
        : ok(await createPost(body, { headers: { 'Idempotency-Key': key } }));
      await dropDraft(person, slot);
      await refreshAfterWrite(client);
      router.replace(`/post/${done.id}`);
    } catch (error) {
      const status = error instanceof ApiError ? error.status : null;
      const code = error instanceof ApiError ? error.code : '';
      setDraft({ ...sent, sentKey: settles(status) || code === 'IDEMPOTENCY_KEY_REUSED' ? null : key });
      if (code === 'IDEMPOTENCY_KEY_REUSED') setNotice(t('sentBefore'));
      else if (code === 'PRECONDITION_FAILED' && postId) {
        setDraft({ ...EMPTY, body: await loadPost(postId) });
        setNotice(t('changedElsewhere'));
      } else setProblem(error);
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="page">
      <h1>{t(postId ? 'editPostTitle' : 'newPostTitle')}</h1>
      {premoderated(session.data) && <p className="muted small">{t('premodNotice')}</p>}
      <form
        className="composer-form"
        onSubmit={(event) => {
          event.preventDefault();
          void submit();
        }}
      >
        <textarea
          name="post"
          aria-label={t('composerPrompt')}
          placeholder={t('composerPrompt')}
          value={draft.body}
          disabled={busy}
          rows={8}
          onChange={(event) => {
            setDraft({ ...draft, body: event.target.value });
            setCaret(event.target.selectionStart);
          }}
          onSelect={(event) => setCaret(event.currentTarget.selectionStart)}
        />
        <MentionSuggestions
          query={query}
          postId={postId}
          onPick={(picked) => {
            const next = insertMention(draft.body, caret, picked.nickname);
            setDraft({ ...draft, body: next.text, mentions: [...draft.mentions, picked] });
            setCaret(next.caret);
          }}
        />
        {length >= max * 0.9 && (
          <span className={length > max ? 'error small' : 'muted small'}>{`${length}/${max}`}</span>
        )}
        <ProblemText error={problem} />
        {notice && <p className="muted small">{notice}</p>}
        <p className="row">
          <button
            type="button"
            className="secondary"
            onClick={() => (isBlank(draft.body) ? router.back() : setAsking('discard'))}
          >
            {t('cancel')}
          </button>
          <button type="submit" disabled={busy || length > max || isBlank(draft.body)}>
            {t(postId ? 'save' : 'postAction')}
          </button>
        </p>
      </form>
      {asking && (
        <dialog open className="sheet" aria-label={t(asking === 'resume' ? 'resumeDraft' : 'discardDraft')}>
          <p>
            <strong>{t(asking === 'resume' ? 'resumeDraft' : 'discardDraft')}</strong>
          </p>
          <p className="row">
            <button
              type="button"
              className="secondary"
              onClick={async () => {
                await dropDraft(person, slot);
                setAsking(null);
                if (asking === 'resume') setDraft(EMPTY);
                else router.back();
              }}
            >
              {t('discard')}
            </button>
            <button
              type="button"
              onClick={() => {
                setAsking(null);
                if (asking === 'discard') router.back();
              }}
            >
              {t(asking === 'resume' ? 'goOn' : 'keepDraft')}
            </button>
          </p>
        </dialog>
      )}
    </main>
  );
}
