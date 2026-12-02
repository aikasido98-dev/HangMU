'use client';

import { staffStepUp, staffStepUpOptions } from '@hangmu/api-client/endpoints/admin/admin';
import { useTranslations } from 'next-intl';
import { useState, useSyncExternalStore } from 'react';

import { ProblemNotice } from '@/components/problem-notice';
import { ok } from '@/lib/answer';
import { keyDeclined, touchKey } from '@/lib/key';

// One question at a time: a second sensitive call that needs the key while the dialog is open
// waits for the same answer.
let pending: { answer: Promise<boolean>; settle: (done: boolean) => void } | null = null;
const listeners = new Set<() => void>();

function changed(): void {
  for (const listener of listeners) listener();
}

/** The step-up hook of the shared fetch (S6): opens the dialog and answers true once the key was
 * touched and accepted, false when the person cancels; the call is then sent again once. */
export function askStepUp(): Promise<boolean> {
  if (pending) return pending.answer;
  let settle: (done: boolean) => void = () => undefined;
  const answer = new Promise<boolean>((resolve) => {
    settle = resolve;
  });
  pending = { answer, settle };
  changed();
  return answer;
}

function finish(done: boolean): void {
  const open = pending;
  pending = null;
  changed();
  open?.settle(done);
}

function subscribe(listener: () => void): () => void {
  listeners.add(listener);
  return () => listeners.delete(listener);
}

const isOpen = () => pending !== null;

/** The dialog of S6 (ADM-01): "Thao tác này cần xác thực lại", touch the key, or cancel. A wrong
 * key shows its string and the dialog stays; the person may try again or cancel. */
export function StepUpDialog() {
  const t = useTranslations('stepUp');
  const open = useSyncExternalStore(subscribe, isOpen, () => false);
  const [problem, setProblem] = useState<unknown>(null);
  const [declined, setDeclined] = useState(false);
  const [busy, setBusy] = useState(false);
  if (!open) return null;

  async function confirm() {
    setBusy(true);
    setProblem(null);
    setDeclined(false);
    try {
      const challenge = ok(await staffStepUpOptions());
      const credential = await touchKey(challenge.public_key);
      await staffStepUp({ challenge_id: challenge.challenge_id, credential });
      finish(true);
    } catch (error) {
      if (keyDeclined(error)) setDeclined(true);
      else setProblem(error);
    } finally {
      setBusy(false);
    }
  }

  return (
    <dialog open className="step-up" aria-label={t('title')}>
      <h2>{t('title')}</h2>
      <p>{t('lead')}</p>
      {declined && <p role="status">{t('declined')}</p>}
      {problem !== null && <ProblemNotice error={problem} />}
      <p className="actions">
        <button type="button" disabled={busy} onClick={() => finish(false)}>
          {t('cancel')}
        </button>
        <button type="button" disabled={busy} onClick={confirm}>
          {t('button')}
        </button>
      </p>
    </dialog>
  );
}
