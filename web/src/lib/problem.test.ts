import { ApiError } from '@hangmu/api-fetch';
import { describe, expect, it } from 'vitest';

import { problemOf } from './problem';

function failed(status: number, code: string, details: Record<string, unknown> | null = null) {
  return new ApiError(status, { code, details, request_id: 'req-7' });
}

describe('problemOf (19.5)', () => {
  it('shows the string of a known code with its support code', () => {
    const problem = problemOf(failed(401, 'ADM_WEBAUTHN_FAILED'));
    expect(problem).toEqual({ key: 'errors.ADM_WEBAUTHN_FAILED', supportCode: 'req-7' });
    expect(problemOf(failed(409, 'SOMETHING_NEW')).key).toBe('errors.INTERNAL_ERROR');
  });

  it('says "Bạn không có quyền" on any 403', () => {
    expect(problemOf(failed(403, 'FORBIDDEN')).key).toBe('problems.forbidden');
  });

  it('says how long to wait after a 429, in minutes from one minute up (S7)', () => {
    const lock = problemOf(failed(429, 'RATE_LIMITED', { retry_after_seconds: 840 }));
    expect(lock).toMatchObject({ key: 'problems.waitMinutes', values: { minutes: 14 } });
    const short = problemOf(failed(429, 'RATE_LIMITED', { retry_after_seconds: 12 }));
    expect(short).toMatchObject({ key: 'problems.waitSeconds', values: { seconds: 12 } });
  });

  it('calls a failure without an answer a service problem', () => {
    expect(problemOf(new TypeError('fetch failed'))).toEqual({
      key: 'errors.SERVICE_UNAVAILABLE',
      supportCode: null,
    });
  });
});
