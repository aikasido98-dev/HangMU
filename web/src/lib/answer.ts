/** The body of a 2xx answer of a generated call; the shared fetch throws on any other status. */
export function ok<R extends { status: number; data: unknown }>(
  response: R,
): Extract<R, { status: 200 | 201 | 202 }>['data'] {
  return response.data as Extract<R, { status: 200 | 201 | 202 }>['data'];
}
