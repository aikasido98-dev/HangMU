'use client';

import {
  changeMyConsent,
  useCurrentLegalDocuments,
} from '@hangmu/api-client/endpoints/privacy/privacy';
import { useTranslations } from 'next-intl';
import { type FormEvent, useState } from 'react';

import { AuthFrame } from '@/components/auth-frame';
import { ProblemText } from '@/components/problem-text';
import { ok } from '@/lib/answer';
import { useGoOn, useStepGuard } from '@/lib/step';

const REQUIRED = [
  { consent: 'terms', document: 'terms', label: 'agreeTerms' },
  { consent: 'community_standards', document: 'community_standards', label: 'agreeCommunity' },
  { consent: 'privacy_notice', document: 'privacy', label: 'readPrivacy' },
] as const;

/** AUTH-09 (HM-PRIV-512): the three consents the service needs, each at the version shown, and
 * analytics only when the person switches it on (P-N2 ANL.5). Documents read as plain text. */
export default function Consents() {
  useStepGuard('consents');
  const t = useTranslations('onboarding');
  const goOn = useGoOn();
  const documents = useCurrentLegalDocuments();
  const [agreed, setAgreed] = useState<Record<string, boolean>>({});
  const [analytics, setAnalytics] = useState(false);
  const [reading, setReading] = useState<string | null>(null);
  const [problem, setProblem] = useState<unknown>(null);
  const [busy, setBusy] = useState(false);
  const versions = new Map(
    (documents.data ? ok(documents.data).data : []).map((doc) => [doc.doc_type, doc]),
  );
  const ready = REQUIRED.every((item) => agreed[item.consent]);

  async function submit(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    setProblem(null);
    try {
      for (const item of REQUIRED) {
        const version = versions.get(item.document)?.version;
        const body = { action: 'grant' as const, document_version: version, surface: 'AUTH-09' };
        await changeMyConsent(item.consent, body);
      }
      if (analytics) await changeMyConsent('analytics', { action: 'grant', surface: 'AUTH-09' });
      await goOn();
    } catch (error) {
      setProblem(error);
    } finally {
      setBusy(false);
    }
  }

  const shown = reading ? versions.get(reading) : undefined;
  return (
    <AuthFrame title={t('consentsTitle')}>
      <form onSubmit={submit}>
        {REQUIRED.map((item) => (
          <div className="check" key={item.consent}>
            <label>
              <input
                type="checkbox"
                checked={!!agreed[item.consent]}
                onChange={(event) => setAgreed({ ...agreed, [item.consent]: event.target.checked })}
              />
              {t(item.label)}
            </label>
            <button type="button" className="link" onClick={() => setReading(item.document)}>
              {t('read')}
            </button>
          </div>
        ))}
        <label className="check">
          <input
            type="checkbox"
            checked={analytics}
            onChange={(event) => setAnalytics(event.target.checked)}
          />
          {t('allowAnalytics')}
        </label>
        <ProblemText error={problem ?? documents.error} />
        <button type="submit" className="wide" disabled={!ready || busy || !documents.data}>
          {t('continue')}
        </button>
      </form>
      {shown && (
        <dialog open className="sheet" aria-label={shown.doc_type}>
          <div className="document">{shown.content_md}</div>
          <button type="button" onClick={() => setReading(null)}>
            {t('close')}
          </button>
        </dialog>
      )}
    </AuthFrame>
  );
}
