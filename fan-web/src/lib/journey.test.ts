import { ApiError } from '@hangmu/api-fetch';
import { afterEach, describe, expect, it } from 'vitest';

import { HOME, isLocalPath, pathOf, rememberNext, takeNext } from './journey';
import { nicknameProblem } from './nickname';
import { nationalDigits } from './phone';
import { problemOf } from './problem';

const AT = Date.parse('2026-12-01T08:00:00Z');

afterEach(() => sessionStorage.clear());

describe('the sign-in journey (10 §10.3, HM-NAV-007)', () => {
  it('goes where the server says, and home when nothing is left', () => {
    expect(pathOf('dob', 30)).toBe('/onboarding/dob');
    expect(pathOf('confirm_owner', 30)).toBe('/onboarding/confirm_owner');
    expect(pathOf('none', 30)).toBe(HOME);
  });

  it('comes back to the page kept before sign-in, once, while it is fresh', () => {
    rememberNext('/post/p-1?c=2', AT);
    expect(pathOf('none', 30, AT + 29 * 60_000)).toBe('/post/p-1?c=2');
    expect(pathOf('none', 30, AT + 29 * 60_000)).toBe(HOME); // taken once
    rememberNext('/post/p-1', AT);
    expect(takeNext(30, AT + 31 * 60_000)).toBeNull(); // too old
  });

  it('never keeps a page of another site', () => {
    for (const path of ['//evil.test', 'https://evil.test', '/\\evil.test']) {
      expect(isLocalPath(path), path).toBe(false);
      rememberNext(path, AT);
      expect(takeNext(30, AT)).toBeNull();
    }
  });
});

describe('fields of sign-in', () => {
  it('reads the nine digits after +84 however the number is typed (AUTH-02)', () => {
    expect(nationalDigits('0901 234 567')).toBe('901234567');
    expect(nationalDigits('+84 901234567')).toBe('901234567');
    expect(nationalDigits('90123456')).toBeNull();
  });

  it('names what is wrong with a nickname before asking the server (11 §11.6)', () => {
    expect(nicknameProblem('ab', 3, 20)).toBe('nicknameShort');
    expect(nicknameProblem('a'.repeat(21), 3, 20)).toBe('nicknameLong');
    expect(nicknameProblem('fan cuồng', 3, 20)).toBe('nicknameInvalid');
    expect(nicknameProblem('fan.cuồng_7', 3, 20)).toBeNull();
  });
});

describe('problems of sign-in (03 §3.2)', () => {
  function failed(code: string, details: Record<string, unknown> | null = null) {
    return new ApiError(400, { code, details, request_id: 'req-1' });
  }

  it('says how many tries are left after a wrong code (AUTH-05)', () => {
    const problem = problemOf(failed('AUTH_OTP_INVALID', { attempts_left: 4 }));
    expect(problem).toMatchObject({ key: 'problems.otpWrong', values: { count: 4 } });
    expect(problemOf(failed('AUTH_OTP_INVALID')).key).toBe('errors.AUTH_OTP_INVALID');
  });

  it('says how long to wait, and never shows a code it has no words for', () => {
    const wait = problemOf(failed('RATE_LIMITED', { retry_after_seconds: 42 }));
    expect(wait).toMatchObject({ key: 'problems.waitSeconds', values: { seconds: 42 } });
    expect(problemOf(failed('SOMETHING_NEW')).key).toBe('errors.INTERNAL_ERROR');
  });
});
