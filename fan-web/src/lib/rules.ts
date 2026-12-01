// What the web offers for a text, before the server checks it again (12.3 R2, R5; DEC-065 v4).

export type Status = 'published' | 'pending_moderation' | 'rejected' | 'hidden' | 'removed' | 'deleted';

/** Within `comm.edit.window_minutes` of creation, the end minute included, and only while the
 * text may still change: a removed or refused text stays as it is (12.4, R5). */
export function canEdit(created: string | undefined, status: string, minutes: number | undefined) {
  if (!created || minutes === undefined) return false;
  if (status !== 'published' && status !== 'pending_moderation') return false;
  return Date.now() <= Date.parse(created) + minutes * 60_000;
}

/** A removed or refused text is kept for its author and cannot be deleted (DEC-065 v4). */
export function canDelete(status: string): boolean {
  return status !== 'removed' && status !== 'rejected';
}

/** The length the server checks: code points of the text in NFC, trimmed (12 R1, R2). Counting
 * in NFC like the server lets decomposed Vietnamese reach the limit (a lesson of the app review). */
export function lengthOf(text: string): number {
  return [...text.normalize('NFC').trim()].length;
}

/** Code points that show nothing: controls, spaces, joiners, marks of direction (DEC-065 v4). */
function invisible(code: number): boolean {
  return (
    code <= 0x20 ||
    (code >= 0x7f && code <= 0xa0) ||
    code === 0xad ||
    code === 0x061c ||
    code === 0x1680 ||
    code === 0x180e ||
    (code >= 0x2000 && code <= 0x200f) ||
    (code >= 0x2028 && code <= 0x202f) ||
    (code >= 0x205f && code <= 0x206f) ||
    code === 0x3000 ||
    code === 0xfeff
  );
}

/** A text with nothing visible, only spaces, line breaks or zero-width characters, is empty. */
export function isBlank(text: string): boolean {
  return [...text].every((char) => invisible(char.codePointAt(0)!));
}
