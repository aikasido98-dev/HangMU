import {
  type PublicKeyCredentialCreationOptionsJSON,
  type PublicKeyCredentialRequestOptionsJSON,
  startAuthentication,
  startRegistration,
} from '@simplewebauthn/browser';

type Json = Record<string, unknown>;

/** The person closed the prompt, let it time out or used no key: not a failure of the API, and
 * nothing to count (the API counts only answers it checked, S7). */
export function keyDeclined(error: unknown): boolean {
  return error instanceof Error && (error.name === 'NotAllowedError' || error.name === 'AbortError');
}

/** Answer a challenge of the API with the security key (19 S2: the key verifies its user). */
export async function touchKey(publicKey: Json): Promise<Json> {
  const optionsJSON = publicKey as unknown as PublicKeyCredentialRequestOptionsJSON;
  return (await startAuthentication({ optionsJSON })) as unknown as Json;
}

/** Register the security key the API asked for (a roaming FIDO2 key, resident, verified). */
export async function registerKey(publicKey: Json): Promise<Json> {
  const optionsJSON = publicKey as unknown as PublicKeyCredentialCreationOptionsJSON;
  return (await startRegistration({ optionsJSON })) as unknown as Json;
}
