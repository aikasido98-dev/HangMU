// The cookies of the fan web app (ADR-013 item 2, HM-SEC-506). __Host-: Secure, Path=/, no Domain.
// Lax, so a link from Zalo or Facebook opens signed in; writes still need the CSRF token.

const YEAR_AND_A_MONTH = 400 * 24 * 3600; // the longest a browser keeps a cookie; the API decides

/** The sealed access and refresh tokens: the page's scripts never read them. */
export const SESSION_COOKIE = '__Host-hm_s';
export const SESSION_ATTRIBUTES = {
  httpOnly: true,
  secure: true,
  sameSite: 'lax',
  path: '/',
  maxAge: YEAR_AND_A_MONTH,
} as const;

/** The browser's installation: the "device" of chapter 10 (CR-295 §1.3). */
export const INSTALLATION_COOKIE = '__Host-hm_iid';
export const INSTALLATION_ATTRIBUTES = SESSION_ATTRIBUTES;

/** The CSRF token: the page reads it and sends it back with every write (double submit). */
export const CSRF_ATTRIBUTES = {
  httpOnly: false,
  secure: true,
  sameSite: 'lax',
  path: '/',
} as const;
