import { environmentOf } from '@/components/env-banner';

/** The BFF's settings (DEC-067 item 3); see web/.env.example. */
export interface BffConfig {
  /** Base URL of the API, without /api/v1. */
  apiUrl: string;
  /** The internal key the API asks for in X-Hm-Bff-Key (ADMIN_BFF_KEY of the API). */
  bffKey: string;
  /** AES-256-GCM key of the session cookie: 32 bytes. */
  sessionKey: Buffer;
  /** The admin's exact origin: writes must come from it (19 S4). */
  origin: string;
  /** Proxies in front of the web that append to X-Forwarded-For, the ingress included. */
  proxyHops: number;
}

const LOCAL = { apiUrl: 'http://localhost:8000', origin: 'http://localhost:3000' };

/** Null keeps the portal hidden (404), as the API does without its key (S3). */
export function bffConfig(env: Record<string, string | undefined> = process.env): BffConfig | null {
  const local = ['local', 'ci'].includes(environmentOf(env.HM_ENVIRONMENT));
  const apiUrl = env.HM_API_URL || (local ? LOCAL.apiUrl : '');
  const origin = env.HM_ADMIN_ORIGIN || (local ? LOCAL.origin : '');
  const bffKey = env.HM_BFF_KEY ?? '';
  const sessionKey = Buffer.from(env.HM_SESSION_KEY ?? '', 'base64');
  const proxyHops = Number(env.HM_PROXY_HOPS ?? '1');
  if (!apiUrl || !origin || !bffKey || sessionKey.length !== 32) return null;
  if (!Number.isInteger(proxyHops) || proxyHops < 1) return null;
  return { apiUrl: apiUrl.replace(/\/+$/, ''), bffKey, sessionKey, origin, proxyHops };
}
