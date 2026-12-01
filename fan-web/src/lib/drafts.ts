// Drafts on this browser (HM-COMM-109, ADR-013 item 5): IndexedDB, one row per (person, slot).
// A row keeps the text, the mentions picked in it, and the key and request of a send whose answer
// was not final, so a resend after closing the tab is the same request (DEC-066 item 1; the
// mentions are kept too, a lesson of the app review). Sign-out and an account change clear them.

export interface Mention {
  nickname: string;
  id: string;
}

export interface Draft {
  body: string;
  mentions: Mention[];
  /** The Idempotency-Key of a send that has no final answer yet. */
  sentKey: string | null;
}

const DB = 'hangmu';
const STORE = 'drafts';

function database(): Promise<IDBDatabase> {
  return new Promise((resolve, reject) => {
    const request = indexedDB.open(DB, 1);
    request.onupgradeneeded = () => request.result.createObjectStore(STORE);
    request.onsuccess = () => resolve(request.result);
    request.onerror = () => reject(request.error);
  });
}

async function run<T>(mode: IDBTransactionMode, act: (store: IDBObjectStore) => IDBRequest<T>) {
  const db = await database();
  try {
    return await new Promise<T>((resolve, reject) => {
      const request = act(db.transaction(STORE, mode).objectStore(STORE));
      request.onsuccess = () => resolve(request.result);
      request.onerror = () => reject(request.error);
    });
  } finally {
    db.close();
  }
}

const keyOf = (person: string, slot: string) => `${person}|${slot}`;

export async function readDraft(person: string, slot: string): Promise<Draft | null> {
  if (typeof indexedDB === 'undefined') return null;
  const kept = await run<Draft | undefined>('readonly', (store) => store.get(keyOf(person, slot)));
  return kept ?? null;
}

export async function saveDraft(person: string, slot: string, draft: Draft): Promise<void> {
  if (typeof indexedDB === 'undefined') return;
  await run('readwrite', (store) => store.put(draft, keyOf(person, slot)));
}

export async function dropDraft(person: string, slot: string): Promise<void> {
  if (typeof indexedDB === 'undefined') return;
  await run('readwrite', (store) => store.delete(keyOf(person, slot)));
}

/** Sign-out, a revoked session or another account signing in (DEC-065 item 15). */
export async function forgetDrafts(keep?: string): Promise<void> {
  if (typeof indexedDB === 'undefined') return;
  const keys = await run<IDBValidKey[]>('readonly', (store) => store.getAllKeys());
  const gone = keys.filter((key) => !keep || !String(key).startsWith(`${keep}|`));
  for (const key of gone) await run('readwrite', (store) => store.delete(key));
}

/** The key of a send: the one of an earlier send without a final answer, or a new one. */
export function keyFor(draft: Draft | null): string {
  return draft?.sentKey ?? crypto.randomUUID();
}

/** Whether an answer is final for the key (P-F F.4): 2xx, or a stored refusal (400, 404, 422).
 * Anything else (no answer, 401, 403, 409, 429, 5xx) keeps the key for the resend. */
export function settles(status: number | null): boolean {
  return status !== null && ((status >= 200 && status < 300) || [400, 404, 422].includes(status));
}
