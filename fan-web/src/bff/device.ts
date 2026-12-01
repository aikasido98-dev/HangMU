/** The browser and system an AUTH-11 session row names, read from the User-Agent (CR-295 §3):
 * "Chrome" and "Windows", never the full string. */
export function deviceOf(userAgent: string | null): { model: string; os_version: string } {
  const agent = userAgent ?? '';
  const browser =
    /Edg\//.test(agent)
      ? 'Edge'
      : /OPR\//.test(agent)
        ? 'Opera'
        : /Firefox\//.test(agent)
          ? 'Firefox'
          : /Chrome\//.test(agent)
            ? 'Chrome'
            : /Safari\//.test(agent)
              ? 'Safari'
              : 'Trình duyệt';
  const system = /iPhone|iPad|iPod/.test(agent)
    ? 'iOS'
    : /Android/.test(agent)
      ? 'Android'
      : /Windows/.test(agent)
        ? 'Windows'
        : /Mac OS X|Macintosh/.test(agent)
          ? 'macOS'
          : /Linux/.test(agent)
            ? 'Linux'
            : 'Khác';
  return { model: browser, os_version: system };
}

/** The address `hops` from the right of X-Forwarded-For; an IPv4-mapped IPv6 stays IPv4. */
export function clientIp(headers: Headers, hops: number): string {
  const chain = (headers.get('x-forwarded-for') ?? '')
    .split(',')
    .map((part) => part.trim())
    .filter(Boolean);
  const address = chain[chain.length - hops] ?? '';
  const mapped = address.toLowerCase().startsWith('::ffff:') && address.includes('.');
  return mapped ? address.slice('::ffff:'.length) : address;
}
