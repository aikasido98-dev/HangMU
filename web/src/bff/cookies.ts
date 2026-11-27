// The two cookies of the admin (19 S4, DEC-067 item 3). __Host-: Secure, Path=/, no Domain.

/** The sealed staff token: the page's scripts never read it. */
export const SESSION_COOKIE = '__Host-hm_adm';
export const SESSION_ATTRIBUTES = {
  httpOnly: true,
  secure: true,
  sameSite: 'strict',
  path: '/',
} as const;

/** The CSRF token: the page reads it and sends it back with every write (double submit). */
export const CSRF_ATTRIBUTES = {
  httpOnly: false,
  secure: true,
  sameSite: 'strict',
  path: '/',
} as const;
