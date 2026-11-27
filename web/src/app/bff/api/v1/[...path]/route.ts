import type { NextRequest } from 'next/server';

import { bffConfig } from '@/bff/config';
import { forward } from '@/bff/forward';

// Every call of the admin pages comes here (DEC-067 item 3); see src/bff/forward.ts.
export const dynamic = 'force-dynamic';

async function handle(request: NextRequest, context: RouteContext<'/bff/api/v1/[...path]'>) {
  const { path } = await context.params;
  return forward(request, path, bffConfig());
}

export { handle as DELETE, handle as GET, handle as PATCH, handle as POST, handle as PUT };
