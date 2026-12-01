import type { NextRequest } from 'next/server';

import { fanBffConfig } from '@/bff/config';
import { forward } from '@/bff/forward';

// Every API call of the fan web app comes here (ADR-013 item 2); see src/bff/forward.ts.
export const dynamic = 'force-dynamic';

async function handle(request: NextRequest, context: RouteContext<'/bff/api/v1/[...path]'>) {
  const { path } = await context.params;
  return forward(request, path, fanBffConfig());
}

export { handle as DELETE, handle as GET, handle as PATCH, handle as POST, handle as PUT };
