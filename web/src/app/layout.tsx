import type { Metadata } from 'next';
import { headers } from 'next/headers';
import { NextIntlClientProvider } from 'next-intl';
import { getTranslations } from 'next-intl/server';
import type { ReactNode } from 'react';

import { EnvBanner, environmentOf } from '@/components/env-banner';

import { Providers } from './providers';

import './globals.css';

export async function generateMetadata(): Promise<Metadata> {
  const t = await getTranslations('app');
  // An internal portal: never indexed (19.1).
  return { title: t('title'), robots: { index: false, follow: false } };
}

export default async function RootLayout({ children }: { children: ReactNode }) {
  // Reading the request makes every page dynamic, so each gets the nonce of src/proxy.ts, which
  // Next.js puts on its own scripts (03 §3.10).
  await headers();
  return (
    <html lang="vi">
      <body>
        <NextIntlClientProvider>
          <EnvBanner environment={environmentOf(process.env.HM_ENVIRONMENT)} />
          <Providers>{children}</Providers>
        </NextIntlClientProvider>
      </body>
    </html>
  );
}
