// @vitest-environment node
import { readFileSync } from 'node:fs';

import { StaffRole } from '@hangmu/api-client/model/index';
import { describe, expect, it } from 'vitest';

import messages from '../../messages/vi.json';
import { SHOWN_CODES } from './problem';

const contract = new URL('../../../contracts/strings/errors.vi.yaml', import.meta.url);
const strings = Object.fromEntries(
  [...readFileSync(contract, 'utf8').matchAll(/^([A-Z_]+): (.+)$/gm)].map((m) => [m[1], m[2]]),
);

describe('messages', () => {
  it('shows the error strings of contracts/strings word for word (03 §3.2, TC-API-002)', () => {
    expect(Object.keys(messages.errors).sort()).toEqual([...SHOWN_CODES].sort());
    for (const [code, text] of Object.entries(messages.errors)) expect(text).toBe(strings[code]);
  });

  it('names every staff role of 19.3.2', () => {
    expect(Object.keys(messages.roles).sort()).toEqual(Object.values(StaffRole).sort());
  });
});
