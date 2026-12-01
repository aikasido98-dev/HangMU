// @vitest-environment node
import { readFileSync } from 'node:fs';

import { describe, expect, it } from 'vitest';

import messages from '../../messages/vi.json';
import { SHOWN_CODES } from './problem';

describe('messages (03 §3.2)', () => {
  it('shows the strings of contracts/strings word for word (TC-API-002)', () => {
    const url = new URL('../../../contracts/strings/errors.vi.yaml', import.meta.url);
    const yaml = readFileSync(url, 'utf8');
    const strings = Object.fromEntries(
      [...yaml.matchAll(/^([A-Z_]+): (.+)$/gm)].map((m) => [m[1], m[2]]),
    );
    expect(Object.keys(messages.errors).sort()).toEqual([...SHOWN_CODES].sort());
    for (const [code, text] of Object.entries(messages.errors)) expect(text).toBe(strings[code]);
  });
});
