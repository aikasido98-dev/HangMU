import { ApiError } from '@hangmu/api-fetch';

/** What a screen says when a call fails: the string of the code (03 §3.2), never the code. */
export interface Problem {
  /** A key of messages/vi.json. */
  key: string;
  values?: Record<string, number>;
  /** The support code (X-Request-Id), for "Sao chép mã hỗ trợ" (HM-UX-002). */
  supportCode: string | null;
}

/** Codes whose string the web shows; others fall back to the general error. */
export const SHOWN_CODES = new Set([
  'AUTH_PHONE_INVALID',
  'AUTH_INVITE_INVALID',
  'AUTH_BETA_FULL',
  'AUTH_OTP_RESEND_TOO_SOON',
  'AUTH_OTP_INVALID',
  'AUTH_OTP_LOCKED',
  'AUTH_REQUIRED',
  'AUTH_SESSION_REVOKED',
  'NICKNAME_UNAVAILABLE',
  'NICKNAME_CHANGE_TOO_SOON',
  'CONTENT_BLOCKED',
  'ACCOUNT_RESTRICTED',
  'FORBIDDEN',
  'STATE_TRANSITION_INVALID',
  'PRECONDITION_FAILED',
  'VALIDATION_FAILED',
  'RATE_LIMITED',
  'NOT_FOUND',
  'INTERNAL_ERROR',
  'SERVICE_UNAVAILABLE',
]);

export function problemOf(error: unknown): Problem {
  if (!(error instanceof ApiError)) return { key: 'errors.SERVICE_UNAVAILABLE', supportCode: null };
  const supportCode = error.requestId;
  const left = error.details?.['attempts_left'];
  if (error.code === 'AUTH_OTP_INVALID' && typeof left === 'number') {
    return { key: 'problems.otpWrong', values: { count: left }, supportCode };
  }
  const wait = error.retryAfterSeconds;
  if ((error.code === 'RATE_LIMITED' || error.code === 'AUTH_OTP_RESEND_TOO_SOON') && wait) {
    return wait >= 60
      ? { key: 'problems.waitMinutes', values: { minutes: Math.ceil(wait / 60) }, supportCode }
      : { key: 'problems.waitSeconds', values: { seconds: wait }, supportCode };
  }
  const code = SHOWN_CODES.has(error.code) ? error.code : 'INTERNAL_ERROR';
  return { key: `errors.${code}`, supportCode };
}
