/** The settings of the fan BFF (ADR-013 item 2); see fan-web/.env.example. */
export interface FanBffConfig {
  /** Base URL of the API, without /api/v1. */
  apiUrl: string;
  /** AES-256-GCM key of the session cookie: 32 bytes. */
  sessionKey: Buffer;
  /** The web app's exact origin: writes must come from it. */
  origin: string;
  /** Proxies in front of the web that append to X-Forwarded-For, the ingress included. */
  proxyHops: number;
  /** The build's version, sent as X-App-Version (HM-API-207, CR-295). */
  appVersion: string;
}

const LOCAL = { apiUrl: 'http://localhost:8000', origin: 'http://localhost:3100' };
const VERSION = /^[0-9]{1,4}(\.[0-9]{1,4}){0,2}([-+][0-9A-Za-z.-]{1,32})?$/;

/** Null when a setting is missing: the BFF then answers 503, it has nothing to hide. */
export function fanBffConfig(env: Record<string, string | undefined> = process.env) {
  const local = ['local', 'ci', undefined].includes(env.HM_ENVIRONMENT);
  const apiUrl = env.HM_API_URL || (local ? LOCAL.apiUrl : '');
  const origin = env.HM_FAN_ORIGIN || (local ? LOCAL.origin : '');
  const sessionKey = Buffer.from(env.HM_SESSION_KEY ?? '', 'base64');
  const proxyHops = Number(env.HM_PROXY_HOPS ?? '1');
  const appVersion = env.NEXT_PUBLIC_HM_APP_VERSION || '1.0.0';
  if (!apiUrl || !origin || sessionKey.length !== 32 || !VERSION.test(appVersion)) return null;
  if (!Number.isInteger(proxyHops) || proxyHops < 1) return null;
  const config: FanBffConfig = {
    apiUrl: apiUrl.replace(/\/+$/, ''),
    sessionKey,
    origin,
    proxyHops,
    appVersion,
  };
  return config;
}
