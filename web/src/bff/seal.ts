import { createCipheriv, createDecipheriv, randomBytes } from 'node:crypto';

import { SESSION_COOKIE } from './cookies';

/** What the session cookie holds: the API's staff token, which the browser never reads (S4). */
export interface StaffCookie {
  token: string;
  expiresAt: string;
}

const AAD = Buffer.from(`${SESSION_COOKIE}/v1`);
const IV_BYTES = 12;
const TAG_BYTES = 16;

/** AES-256-GCM, a fresh IV each time: base64url(iv | tag | ciphertext) (DEC-067 item 3). */
export function seal(value: StaffCookie, key: Buffer): string {
  const iv = randomBytes(IV_BYTES);
  const cipher = createCipheriv('aes-256-gcm', key, iv).setAAD(AAD);
  const body = Buffer.concat([cipher.update(JSON.stringify(value), 'utf8'), cipher.final()]);
  return Buffer.concat([iv, cipher.getAuthTag(), body]).toString('base64url');
}

/** The cookie's content, or null when it is absent, altered or sealed with another key. */
export function open(sealed: string | undefined, key: Buffer): StaffCookie | null {
  if (!sealed) return null;
  const raw = Buffer.from(sealed, 'base64url');
  if (raw.length <= IV_BYTES + TAG_BYTES) return null;
  try {
    const decipher = createDecipheriv('aes-256-gcm', key, raw.subarray(0, IV_BYTES)).setAAD(AAD);
    decipher.setAuthTag(raw.subarray(IV_BYTES, IV_BYTES + TAG_BYTES));
    const text = Buffer.concat([
      decipher.update(raw.subarray(IV_BYTES + TAG_BYTES)),
      decipher.final(),
    ]).toString('utf8');
    const value = JSON.parse(text) as Partial<StaffCookie>;
    if (typeof value.token !== 'string' || typeof value.expiresAt !== 'string') return null;
    return { token: value.token, expiresAt: value.expiresAt };
  } catch {
    return null;
  }
}
