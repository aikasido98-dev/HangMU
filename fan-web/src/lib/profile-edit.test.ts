import type { Me } from '@hangmu/api-client/model/me';
import { describe, expect, it } from 'vitest';

import { draftOf, patchOf, yearProblem } from './profile-edit';

const ME: Me = {
  id: 'u-1',
  status: 'active',
  nickname: 'fan.hang_mu',
  avatar_preset: 'p01',
  version: 3,
  next_step: 'none',
  bio: 'Đã theo dõi từ mùa 1999',
  favorite_player_text: null,
  favorite_era_text: null,
  favorite_topics_text: 'Chiến thuật',
  fan_since_year: 1999,
  field_visibility: {
    bio: 'public',
    favorite_player_text: 'public',
    favorite_era_text: 'public',
    favorite_topics_text: 'followers',
    fan_since_year: 'public',
    follow_lists: 'public',
    prediction_stats: 'public',
  },
  nickname_changeable_at: null,
};

describe('PROF-03, what a save sends (HM-API-202, HM-PROF-001)', () => {
  it('sends nothing when nothing changed', () => {
    expect(patchOf(draftOf(ME), draftOf(ME))).toEqual({});
  });

  it('sends only what changed; an emptied field is null', () => {
    const before = draftOf(ME);
    const after = {
      ...before,
      texts: { ...before.texts, bio: '  ', favorite_player_text: 'Số 7 huyền thoại' },
      year: '',
    };
    expect(patchOf(before, after)).toEqual({
      bio: null,
      favorite_player_text: 'Số 7 huyền thoại',
      fan_since_year: null,
    });
  });

  it('sends a changed level alone, and a trimmed nickname', () => {
    const before = draftOf(ME);
    const after = {
      ...before,
      nickname: ' fan.hang_mu2 ',
      seen: { ...before.seen, bio: 'private' as const },
    };
    expect(patchOf(before, after)).toEqual({
      nickname: 'fan.hang_mu2',
      field_visibility: { bio: 'private' },
    });
  });

  it('accepts an empty year or one from the first year to now', () => {
    expect(yearProblem('', 1900, 2026)).toBe(false);
    expect(yearProblem('1999', 1900, 2026)).toBe(false);
    expect(yearProblem('1899', 1900, 2026)).toBe(true);
    expect(yearProblem('2027', 1900, 2026)).toBe(true);
    expect(yearProblem('19a9', 1900, 2026)).toBe(true);
  });
});
