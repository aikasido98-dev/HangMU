'use client';

import { ApiError } from '@hangmu/api-fetch';
import {
  getReadMeQueryKey,
  nicknameAvailability,
  updateMe,
  useReadMe,
} from '@hangmu/api-client/endpoints/profile/profile';
import type { Me } from '@hangmu/api-client/model/me';
import { useQueryClient } from '@tanstack/react-query';
import { useRouter } from 'next/navigation';
import { useTranslations } from 'next-intl';
import { type FormEvent, useEffect, useState } from 'react';

import { ProblemText } from '@/components/problem-text';
import { VisibilitySelect } from '@/components/profile/visibility-select';
import { ok } from '@/lib/answer';
import { useClientValue } from '@/lib/client-config';
import { nicknameProblem } from '@/lib/nickname';
import { draftOf, patchOf, type ProfileText, TEXTS, yearProblem } from '@/lib/profile-edit';
import { lengthOf } from '@/lib/rules';

const CHECK_AFTER_MS = 400;
const LABELS: Record<ProfileText, string> = {
  bio: 'bio',
  favorite_player_text: 'favoritePlayer',
  favorite_era_text: 'favoriteEra',
  favorite_topics_text: 'favoriteTopics',
};

/** PROF-03 (11 §11.5): the fields of HM-PROF-001 with who sees each next to it (HM-PROF-101).
 * The nickname changes at most once per period (HM-PROF-107): until then it is locked, with the
 * date. A save sends what changed with If-Match; a profile changed elsewhere reloads. */
export default function EditProfile() {
  const t = useTranslations('profileEdit');
  const me = useReadMe();
  const [conflict, setConflict] = useState(0);
  if (me.isError) return <ProblemText error={me.error} />;
  if (!me.data) return <p className="page muted">{t('loading')}</p>;
  return (
    <Editor
      key={conflict}
      me={ok(me.data)}
      conflict={conflict > 0}
      onConflict={async () => {
        await me.refetch();
        setConflict((count) => count + 1);
      }}
    />
  );
}

function Editor({ me, conflict, onConflict }: { me: Me; conflict: boolean; onConflict: () => void }) {
  const t = useTranslations('profileEdit');
  const onboarding = useTranslations('onboarding');
  const router = useRouter();
  const client = useQueryClient();
  const nickMin = useClientValue('prof.nickname.min_chars');
  const nickMax = useClientValue('prof.nickname.max_chars');
  const bioMax = useClientValue('prof.bio.max_chars');
  const textMax = useClientValue('prof.favorite_text.max_chars');
  const firstYear = useClientValue('prof.fan_since.min_year');
  // What the form was opened on: a save changes only what the person changed, and If-Match makes
  // an edit made elsewhere in the meantime a conflict, never a silent overwrite.
  const [{ base, version }] = useState(() => ({ base: draftOf(me), version: me.version ?? 0 }));
  const [draft, setDraft] = useState(base);
  const [now] = useState(() => new Date());
  const [free, setFree] = useState<boolean | null>(null);
  const [problem, setProblem] = useState<unknown>(null);
  const [busy, setBusy] = useState(false);

  const nickname = draft.nickname.trim();
  const renamed = nickname !== base.nickname;
  const lockedUntil =
    me.nickname_changeable_at && new Date(me.nickname_changeable_at) > now
      ? new Date(me.nickname_changeable_at)
      : null;
  const nickLocal =
    renamed && nickMin !== undefined && nickMax !== undefined
      ? nicknameProblem(nickname, nickMin, nickMax)
      : null;
  const yearWrong = firstYear !== undefined && yearProblem(draft.year, firstYear, now.getFullYear());
  const maxOf = (key: ProfileText) => (key === 'bio' ? bioMax : textMax);
  const tooLong = TEXTS.some((key) => {
    const max = maxOf(key);
    return max !== undefined && lengthOf(draft.texts[key].trim()) > max;
  });

  useEffect(() => {
    if (!renamed || nickLocal || !nickname) return;
    let gone = false;
    const timer = setTimeout(async () => {
      try {
        const answer = ok(await nicknameAvailability({ nickname }));
        if (!gone) setFree(answer.available);
      } catch {
        if (!gone) setFree(null);
      }
    }, CHECK_AFTER_MS);
    return () => {
      gone = true;
      clearTimeout(timer);
    };
  }, [renamed, nickLocal, nickname]);

  async function submit(event: FormEvent) {
    event.preventDefault();
    const patch = patchOf(base, draft);
    if (Object.keys(patch).length === 0) return router.push('/profile');
    setBusy(true);
    setProblem(null);
    try {
      await updateMe(patch, { headers: { 'If-Match': `"v${version}"` } });
      await client.invalidateQueries({ queryKey: getReadMeQueryKey() });
      router.push('/profile');
    } catch (error) {
      if (error instanceof ApiError && error.status === 412) onConflict();
      else setProblem(error);
    } finally {
      setBusy(false);
    }
  }

  const blocked = busy || !!nickLocal || (renamed && free === false) || yearWrong || tooLong;
  return (
    <main className="page">
      <h1>{t('title')}</h1>
      {conflict && <p role="status">{t('changedElsewhere')}</p>}
      <form className="card" onSubmit={submit} noValidate>
        <label className="field">
          <span>{t('nickname')}</span>
          <input
            name="nickname"
            value={draft.nickname}
            disabled={lockedUntil !== null}
            maxLength={nickMax}
            onChange={(event) => {
              setFree(null);
              setDraft({ ...draft, nickname: event.target.value });
            }}
          />
          {lockedUntil && (
            <span className="muted small">
              {t('nicknameWait', { date: lockedUntil.toLocaleDateString('vi-VN') })}
            </span>
          )}
          {nickLocal && <span className="error">{onboarding(nickLocal)}</span>}
          {renamed && !nickLocal && free === true && <span className="ok">{onboarding('nicknameFree')}</span>}
          {renamed && free === false && <span className="error">{t('nicknameTaken')}</span>}
        </label>
        {TEXTS.map((key) => {
          const max = maxOf(key);
          const length = lengthOf(draft.texts[key].trim());
          return (
            <div key={key}>
              <label className="field">
                <span>{t(LABELS[key])}</span>
                {key === 'bio' ? (
                  <textarea
                    name={key}
                    rows={3}
                    value={draft.texts[key]}
                    onChange={(event) =>
                      setDraft({ ...draft, texts: { ...draft.texts, [key]: event.target.value } })
                    }
                  />
                ) : (
                  <input
                    name={key}
                    value={draft.texts[key]}
                    onChange={(event) =>
                      setDraft({ ...draft, texts: { ...draft.texts, [key]: event.target.value } })
                    }
                  />
                )}
                {max !== undefined && (
                  <span className={length > max ? 'error small' : 'muted small'}>
                    {t('counter', { count: length, max })}
                  </span>
                )}
              </label>
              <VisibilitySelect
                label={t('whoSees')}
                value={draft.seen[key]}
                onChange={(level) => setDraft({ ...draft, seen: { ...draft.seen, [key]: level } })}
              />
            </div>
          );
        })}
        <div>
          <label className="field">
            <span>{t('fanSince')}</span>
            <input
              name="fan_since_year"
              inputMode="numeric"
              value={draft.year}
              aria-invalid={yearWrong}
              onChange={(event) => setDraft({ ...draft, year: event.target.value.replace(/\D/g, '').slice(0, 4) })}
            />
            {yearWrong && firstYear !== undefined && (
              <span className="error">{t('yearRange', { min: firstYear, max: now.getFullYear() })}</span>
            )}
          </label>
          <VisibilitySelect
            label={t('whoSees')}
            value={draft.seen.fan_since_year}
            onChange={(level) => setDraft({ ...draft, seen: { ...draft.seen, fan_since_year: level } })}
          />
        </div>
        <ProblemText error={problem} />
        <p className="row">
          <button type="button" className="secondary" onClick={() => router.back()}>
            {t('cancel')}
          </button>
          <button type="submit" disabled={blocked}>
            {t('save')}
          </button>
        </p>
      </form>
    </main>
  );
}
