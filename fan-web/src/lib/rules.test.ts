import { afterEach, describe, expect, it, vi } from 'vitest';

import { partsOf } from '@/components/community/linked-text';

import { canDelete, canEdit, isBlank, lengthOf } from './rules';
import { ago } from './time';

afterEach(() => vi.useRealTimers());

describe('what a text may do (12 R1, R2, R5)', () => {
  it('counts like the server: code points in NFC, trimmed', () => {
    const decomposed = 'Việt'.normalize('NFD');
    expect(decomposed.length).toBeGreaterThan(4);
    expect(lengthOf(`  ${decomposed}  `)).toBe(4); // a lesson of the app review
  });

  it('takes a text of spaces and zero-width characters for empty', () => {
    expect(isBlank(' \n​﻿　')).toBe(true);
    expect(isBlank('​ a')).toBe(false);
  });

  it('edits within the window, end minute included, and never a removed text', () => {
    vi.useFakeTimers({ now: Date.parse('2026-12-01T08:15:00Z') });
    const created = '2026-12-01T08:00:00Z';
    expect(canEdit(created, 'published', 15)).toBe(true);
    expect(canEdit(created, 'published', 14)).toBe(false);
    expect(canEdit(created, 'removed', 60)).toBe(false);
    expect(canDelete('rejected')).toBe(false);
    expect(canDelete('pending_moderation')).toBe(true);
  });
});

describe('when (P-E E.10)', () => {
  it('reads like the app: just now, minutes, hours, yesterday, then the date', () => {
    const now = new Date(2026, 11, 1, 10, 0);
    expect(ago(new Date(2026, 11, 1, 9, 59, 30).toISOString(), now)).toEqual({ key: 'justNow' });
    expect(ago(new Date(2026, 11, 1, 9, 15).toISOString(), now)).toEqual({ key: 'minutesAgo', n: 45 });
    expect(ago(new Date(2026, 11, 1, 1, 0).toISOString(), now)).toEqual({ key: 'hoursAgo', n: 9 });
    expect(ago(new Date(2026, 10, 30, 8, 0).toISOString(), now)).toEqual({ key: 'yesterday' });
    expect(ago(new Date(2025, 10, 8, 8, 0).toISOString(), now)).toEqual({
      key: 'date',
      text: '08/11/2025',
    });
    const thisYear = ago(new Date(2026, 10, 8, 8, 0).toISOString(), now);
    expect(thisYear).toMatchObject({ key: 'date' });
    expect('text' in thisYear && thisYear.text.endsWith(', 08/11')).toBe(true);
  });
});

describe('links in a text (DEC-050)', () => {
  it('finds the links and leaves the rest as plain text', () => {
    const parts = partsOf('Xem https://bbc.co.uk/sport/football. Hay! <b>x</b>');
    expect(parts).toEqual([
      { text: 'Xem ' },
      { text: 'https://bbc.co.uk/sport/football', href: 'https://bbc.co.uk/sport/football' },
      { text: '. Hay! <b>x</b>' },
    ]);
  });
});
