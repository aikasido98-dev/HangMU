const PATTERN = /^[\p{L}\p{N}._]+$/u;

/** What is wrong with a nickname before asking the server (11 §11.6): a key of the onboarding
 * messages, or null. The server checks again, and says only yes or no. */
export function nicknameProblem(name: string, min: number, max: number): string | null {
  const length = [...name].length;
  if (length < min) return 'nicknameShort';
  if (length > max) return 'nicknameLong';
  return PATTERN.test(name) ? null : 'nicknameInvalid';
}
