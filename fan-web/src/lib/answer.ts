/** The body of a 2xx answer of a generated call; the shared fetch throws on any other status. */
export function ok<R extends { status: number; data: unknown }>(
  response: R,
): Extract<R, { status: 200 | 201 | 202 }>['data'] {
  return response.data as Extract<R, { status: 200 | 201 | 202 }>['data'];
}

/** A fresh Idempotency-Key for one intent (P-F F.4): a retry of that intent reuses it. */
export function intentKey(): string {
  return crypto.randomUUID();
}

/** The API checks this field against X-Installation-Id; the BFF fills in the real value. */
export const FILLED_BY_BFF = '00000000-0000-4000-8000-000000000000';
