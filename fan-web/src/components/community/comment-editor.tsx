'use client';

import { ApiError } from '@hangmu/api-fetch';
import { editComment } from '@hangmu/api-client/endpoints/community/community';
import type { Comment } from '@hangmu/api-client/model/index';
import { useQueryClient } from '@tanstack/react-query';
import { useTranslations } from 'next-intl';
import { useState } from 'react';

import { ProblemText } from '@/components/problem-text';
import { useClientValue } from '@/lib/client-config';
import { isBlank, lengthOf } from '@/lib/rules';

/** Editing my comment within comm.edit.window_minutes (HM-COMM-103, DEC-065 items 3 and 8): the
 * text only, with If-Match on the version the editor opened on. The mentions already recorded
 * stay (an edit adds mentions, it never removes one). A comment changed elsewhere meanwhile is a
 * conflict: the thread reloads and the editor reopens on the latest text, saying so. */
export function CommentEditor(props: {
  comment: Comment;
  conflict: boolean;
  onConflict: () => Promise<void>;
  onClose: () => void;
}) {
  const t = useTranslations('community');
  const client = useQueryClient();
  const max = useClientValue('comm.comment.max_chars');
  const [{ version }] = useState(() => ({ version: props.comment.version ?? 1 }));
  const [body, setBody] = useState(props.comment.body ?? '');
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState<unknown>(null);
  const length = lengthOf(body);
  const tooLong = max !== undefined && length > max;

  async function save() {
    setBusy(true);
    setProblem(null);
    try {
      const headers = { 'If-Match': `"v${version}"` };
      await editComment(props.comment.id, { body: body.normalize('NFC') }, { headers });
      await client.invalidateQueries({ queryKey: ['comments'] });
      props.onClose();
    } catch (error) {
      if (error instanceof ApiError && error.status === 412) await props.onConflict();
      else setProblem(error);
    } finally {
      setBusy(false);
    }
  }

  return (
    <form
      className="composer-form"
      onSubmit={(event) => {
        event.preventDefault();
        void save();
      }}
    >
      {props.conflict && <p role="status">{t('changedElsewhere')}</p>}
      <textarea
        name="comment_edit"
        aria-label={t('editComment')}
        value={body}
        disabled={busy}
        onChange={(event) => setBody(event.target.value)}
      />
      {max !== undefined && length >= max * 0.9 && (
        <span className={tooLong ? 'error small' : 'muted small'}>{`${length}/${max}`}</span>
      )}
      <ProblemText error={problem} />
      <p className="row">
        <button type="button" className="secondary" disabled={busy} onClick={props.onClose}>
          {t('cancel')}
        </button>
        <button type="submit" disabled={busy || tooLong || isBlank(body)}>
          {t('save')}
        </button>
      </p>
    </form>
  );
}
