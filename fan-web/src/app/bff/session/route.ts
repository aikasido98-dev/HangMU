import type { NextRequest } from 'next/server';

import { fanBffConfig } from '@/bff/config';
import { sessionInfo } from '@/bff/forward';

// Who is signed in, for shaping screens (src/bff/forward.ts sessionInfo).
export const dynamic = 'force-dynamic';

export function GET(request: NextRequest) {
  return sessionInfo(request, fanBffConfig());
}
