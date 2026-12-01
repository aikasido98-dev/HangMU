'use client';

import { useGetConfig } from '@hangmu/api-client/endpoints/platform/platform';

import { ok } from './answer';

/** A parameter the API sends to clients (GET /config, DEC-064 item 10): the web never writes a
 * registry value itself. Undefined until the config has loaded. */
export function useClientValue<T = number>(key: string): T | undefined {
  const config = useGetConfig({ query: { staleTime: 5 * 60_000 } });
  if (!config.data) return undefined;
  const values = ok(config.data).values as Record<string, unknown>;
  return values[key] as T | undefined;
}
