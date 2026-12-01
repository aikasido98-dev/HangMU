/** The nine digits after +84 (AUTH-02): spaces, a leading 0 or 84 are dropped; null when the
 * count is wrong. The server checks the number again (HM-AUTH-002). */
export function nationalDigits(typed: string): string | null {
  const digits = typed.replace(/\D/g, '').replace(/^84(?=\d{9}$)/, '').replace(/^0/, '');
  return digits.length === 9 ? digits : null;
}
