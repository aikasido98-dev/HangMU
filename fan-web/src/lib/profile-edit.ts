import type { FieldVisibility } from '@hangmu/api-client/model/fieldVisibility';
import type { FieldVisibilityPatch } from '@hangmu/api-client/model/fieldVisibilityPatch';
import type { Me } from '@hangmu/api-client/model/me';
import type { UpdateMeBody } from '@hangmu/api-client/model/updateMeBody';

/** The optional texts of a profile (HM-PROF-001), in the order PROF-03 shows them. */
export const TEXTS = ['bio', 'favorite_player_text', 'favorite_era_text', 'favorite_topics_text'] as const;
export type ProfileText = (typeof TEXTS)[number];

export interface ProfileDraft {
  nickname: string;
  texts: Record<ProfileText, string>;
  year: string;
  seen: FieldVisibility;
}

const EVERYONE: FieldVisibility = {
  bio: 'public',
  favorite_player_text: 'public',
  favorite_era_text: 'public',
  favorite_topics_text: 'public',
  fan_since_year: 'public',
  follow_lists: 'public',
  prediction_stats: 'public',
};

/** What the form starts from: the profile as the server has it. */
export function draftOf(me: Me): ProfileDraft {
  const texts = Object.fromEntries(TEXTS.map((key) => [key, me[key] ?? ''])) as ProfileDraft['texts'];
  return {
    nickname: me.nickname ?? '',
    texts,
    year: me.fan_since_year ? String(me.fan_since_year) : '',
    seen: me.field_visibility ?? EVERYONE,
  };
}

/** What changed, as a JSON Merge Patch (HM-API-202): a field left out stays, an emptied field is
 * null, and only the visibility levels that changed are sent. Texts go as typed: the server
 * normalises them (NFC, no control or bidi characters). */
export function patchOf(before: ProfileDraft, after: ProfileDraft): UpdateMeBody {
  const patch: UpdateMeBody = {};
  if (after.nickname.trim() !== before.nickname) patch.nickname = after.nickname.trim();
  for (const key of TEXTS) {
    const text = after.texts[key].trim();
    if (text !== before.texts[key].trim()) patch[key] = text || null;
  }
  if (after.year.trim() !== before.year) patch.fan_since_year = after.year.trim() ? Number(after.year) : null;
  const seen: FieldVisibilityPatch = {};
  for (const key of Object.keys(after.seen) as (keyof FieldVisibility)[]) {
    if (after.seen[key] !== before.seen[key]) seen[key] = after.seen[key];
  }
  if (Object.keys(seen).length > 0) patch.field_visibility = seen;
  return patch;
}

/** A year a fan may give (11 HM-PROF-001): empty, or from the configured first year to this one. */
export function yearProblem(year: string, first: number, now: number): boolean {
  if (!year.trim()) return false;
  const value = Number(year);
  return !Number.isInteger(value) || value < first || value > now;
}
