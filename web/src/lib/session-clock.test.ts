import { describe, expect, it } from 'vitest';

import { clockText, secondsLeft } from './session-clock';

const AT = Date.parse('2026-11-28T08:00:00Z');

describe('session clock (19.5, S5)', () => {
  it('counts to the earlier of the idle limit and the maximum', () => {
    const late = '2026-11-28T16:00:00Z';
    expect(secondsLeft(AT, AT, 900, late)).toBe(900);
    expect(secondsLeft(AT + 60_000, AT, 900, late)).toBe(840);
    expect(secondsLeft(AT, AT, 900, '2026-11-28T08:05:00Z')).toBe(300);
    expect(secondsLeft(AT + 901_000, AT, 900, late)).toBe(0);
  });

  it('reads as minutes and seconds, with hours past the first hour', () => {
    expect(clockText(900)).toBe('15:00');
    expect(clockText(59)).toBe('00:59');
    expect(clockText(28_799)).toBe('7:59:59');
  });
});
