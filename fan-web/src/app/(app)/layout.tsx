import type { ReactNode } from 'react';

import { AppShell } from '@/components/shell/app-shell';

/** Every screen after sign-in sits in the responsive shell (ADR-013 item 4). */
export default function AppLayout({ children }: { children: ReactNode }) {
  return <AppShell>{children}</AppShell>;
}
