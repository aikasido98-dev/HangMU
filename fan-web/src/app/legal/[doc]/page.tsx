'use client';

import { useCurrentLegalDocuments } from '@hangmu/api-client/endpoints/privacy/privacy';
import { useTranslations } from 'next-intl';
import { use } from 'react';

import { AuthFrame } from '@/components/auth-frame';
import { ProblemText } from '@/components/problem-text';
import { ok } from '@/lib/answer';

/** The address of each document (P-E E.2: /legal/{terms|privacy|guidelines}) and its type. */
const DOCUMENTS = {
  terms: { type: 'terms', title: 'terms' },
  privacy: { type: 'privacy', title: 'privacy' },
  guidelines: { type: 'community_standards', title: 'communityStandards' },
} as const;

/** The current version of a legal document, readable without an account (HM-LEGAL-008,
 * HM-AUTH-009; ASM-394: the text comes from the API, the web is its page). Shown as plain text,
 * as on AUTH-09. */
export default function LegalDocument({ params }: PageProps<'/legal/[doc]'>) {
  const { doc } = use(params);
  const t = useTranslations('welcome');
  const common = useTranslations('common');
  const documents = useCurrentLegalDocuments();
  const wanted = Object.hasOwn(DOCUMENTS, doc) ? DOCUMENTS[doc as keyof typeof DOCUMENTS] : null;
  const shown = documents.data
    ? ok(documents.data).data.find((item) => item.doc_type === wanted?.type)
    : undefined;
  return (
    <AuthFrame title={wanted ? t(wanted.title) : undefined}>
      {documents.isError && <ProblemText error={documents.error} />}
      {!documents.data && !documents.isError && <p className="muted">{common('loading')}</p>}
      {documents.data && !shown && <p>{common('notFound')}</p>}
      {shown && (
        <>
          <p className="muted small">
            {common('documentVersion', {
              version: shown.version,
              date: new Date(shown.effective_at).toLocaleDateString('vi-VN'),
            })}
          </p>
          <div className="document">{shown.content_md}</div>
        </>
      )}
    </AuthFrame>
  );
}
