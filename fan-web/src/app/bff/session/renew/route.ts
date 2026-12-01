import type { NextRequest } from 'next/server';

import { fanBffConfig } from '@/bff/config';
import { renewNow } from '@/bff/forward';

// The page asks for new tokens after a step that changes the session's scope (src/bff/forward.ts).
export const dynamic = 'force-dynamic';

export async function POST(request: NextRequest) {
  return renewNow(request, fanBffConfig());
}
