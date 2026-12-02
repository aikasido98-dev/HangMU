'use client';

import { ApiError } from '@hangmu/api-fetch';
import { getReadMeQueryKey, updateMe, useReadMe } from '@hangmu/api-client/endpoints/profile/profile';
import type { FieldVisibility } from '@hangmu/api-client/model/fieldVisibility';
import type { Me } from '@hangmu/api-client/model/me';
import { useQueryClient } from '@tanstack/react-query';
import { useTranslations } from 'next-intl';
import { type FormEvent, useState } from 'react';

import { ProblemText } from '@/components/problem-text';
import { VisibilitySelect } from '@/components/profile/visibility-select';
import { ok } from '@/lib/answer';
import { draftOf, patchOf } from '@/lib/profile-edit';

const ROWS: { key: keyof FieldVisibility; label: string; ns: 'profileEdit' | 'privacy' }[] = [
  { key: 'bio', label: 'bio', ns: 'profileEdit' },
  { key: 'favorite_player_text', label: 'favoritePlayer', ns: 'profileEdit' },
  { key: 'favorite_era_text', label: 'favoriteEra', ns: 'profileEdit' },
  { key: 'favorite_topics_text', label: 'favoriteTopics', ns: 'profileEdit' },
  { key: 'fan_since_year', label: 'fanSince', ns: 'profileEdit' },
  { key: 'follow_lists', label: 'followLists', ns: 'privacy' },
  { key: 'prediction_stats', label: 'predictionStats', ns: 'privacy' },
];

/** PRIV-01 (P-E E.3, E.9.6): who sees each optional field, the follow lists and the prediction
 * statistics (HM-PROF-101, HM-PROF-103); nickname and avatar are always shown to members
 * (HM-PROF-102). Who may message me comes with the chat slice. */
export default function Privacy() {
  const t = useTranslations('privacy');
  const me = useReadMe();
  const [conflict, setConflict] = useState(0);
  if (me.isError) return <ProblemText error={me.error} />;
  if (!me.data) return <p className="page muted">{t('loading')}</p>;
  return (
    <Levels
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

function Levels({ me, conflict, onConflict }: { me: Me; conflict: boolean; onConflict: () => void }) {
  const t = useTranslations('privacy');
  const fields = useTranslations('profileEdit');
  const client = useQueryClient();
  // The levels the page was opened on, and their version: If-Match turns a change made elsewhere
  // into a conflict; a save moves both to what the server answered.
  const [{ base, version }, setLoaded] = useState(() => ({
    base: draftOf(me),
    version: me.version ?? 0,
  }));
  const [seen, setSeen] = useState(base.seen);
  const [saved, setSaved] = useState(false);
  const [problem, setProblem] = useState<unknown>(null);
  const [busy, setBusy] = useState(false);
  const patch = patchOf(base, { ...base, seen });

  async function submit(event: FormEvent) {
    event.preventDefault();
    if (!patch.field_visibility) return;
    setBusy(true);
    setProblem(null);
    try {
      const after = ok(await updateMe(patch, { headers: { 'If-Match': `"v${version}"` } }));
      setLoaded({ base: draftOf(after), version: after.version ?? version + 1 });
      setSaved(true);
      await client.invalidateQueries({ queryKey: getReadMeQueryKey() });
    } catch (error) {
      if (error instanceof ApiError && error.status === 412) onConflict();
      else setProblem(error);
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="page">
      <h1>{t('title')}</h1>
      <p className="muted">{t('intro')}</p>
      {conflict && <p role="status">{fields('changedElsewhere')}</p>}
      <form className="card list" onSubmit={submit}>
        {ROWS.map((row) => (
          <VisibilitySelect
            key={row.key}
            label={row.ns === 'privacy' ? t(row.label) : fields(row.label)}
            value={seen[row.key]}
            onChange={(level) => {
              setSaved(false);
              setSeen({ ...seen, [row.key]: level });
            }}
          />
        ))}
        <ProblemText error={problem} />
        {saved && <p role="status">{t('saved')}</p>}
        <button type="submit" disabled={busy || !patch.field_visibility}>
          {t('save')}
        </button>
      </form>
    </main>
  );
}
