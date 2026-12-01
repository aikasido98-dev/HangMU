'use client';

import { listMentionCandidates } from '@hangmu/api-client/endpoints/community/community';
import type { Author } from '@hangmu/api-client/model/index';
import { useEffect, useState } from 'react';

import { ok } from '@/lib/answer';
import type { Mention } from '@/lib/drafts';

const TYPING = /(?:^|\s)@([\p{L}\p{N}._]{1,30})$/u;
const ASK_AFTER_MS = 250;

/** The "@name" being typed just before the caret, or null. */
export function typedMention(text: string, caret: number): string | null {
  return TYPING.exec(text.slice(0, caret))?.[1] ?? null;
}

/** Puts "@nickname " in place of what was typed after "@", and returns the new text and caret. */
export function insertMention(text: string, caret: number, nickname: string) {
  const typed = typedMention(text, caret) ?? '';
  const start = caret - typed.length - 1;
  const before = text.slice(0, start);
  const inserted = `@${nickname} `;
  return { text: `${before}${inserted}${text.slice(caret)}`, caret: before.length + inserted.length };
}

/** Suggestions for "@": only members the API offers for this post (12 R7, never a minor's age
 * or a blocked relation). Picking one records it, so the mention is sent with the text. */
export function MentionSuggestions(props: {
  query: string | null;
  postId?: string;
  onPick: (picked: Mention) => void;
}) {
  const { query, postId, onPick } = props;
  const [found, setFound] = useState<Author[]>([]);
  useEffect(() => {
    if (!query) return;
    let gone = false;
    const timer = setTimeout(async () => {
      try {
        const answer = ok(await listMentionCandidates({ q: query, ...(postId ? { post_id: postId } : {}) }));
        if (!gone) setFound(answer.data);
      } catch {
        if (!gone) setFound([]);
      }
    }, ASK_AFTER_MS);
    return () => {
      gone = true;
      clearTimeout(timer);
    };
  }, [query, postId]);
  if (!query || found.length === 0) return null;
  return (
    <ul className="suggestions" role="listbox">
      {found.map((member) => (
        <li key={member.id} role="option" aria-selected={false}>
          <button type="button" className="link" onClick={() => onPick({ nickname: member.nickname, id: member.id })}>
            @{member.nickname}
          </button>
        </li>
      ))}
    </ul>
  );
}
