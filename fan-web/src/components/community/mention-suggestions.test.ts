import { describe, expect, it } from 'vitest';

import { insertMention, typedMention } from './mention-suggestions';

describe('"@" while typing (12 R7)', () => {
  it('reads the name typed after "@" just before the caret', () => {
    expect(typedMention('Chào @Fa', 8)).toBe('Fa');
    expect(typedMention('email a@b', 9)).toBeNull(); // not after a space
    expect(typedMention('@fan.cuồng', 10)).toBe('fan.cuồng');
    expect(typedMention('Chào @Fa ', 9)).toBeNull();
  });

  it('puts the picked nickname in place and moves the caret after it', () => {
    expect(insertMention('Chào @Fa hôm nay', 8, 'Fan.Bac')).toEqual({
      text: 'Chào @Fan.Bac  hôm nay',
      caret: 14,
    });
  });
});
