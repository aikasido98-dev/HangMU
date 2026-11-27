import type { Metadata } from 'next';
import { NextIntlClientProvider } from 'next-intl';
import { getTranslations } from 'next-intl/server';
import type { ReactNode } from 'react';

import { EnvBanner, environmentOf } from '@/components/env-banner';

import './globals.css';

export async function generateMetadata(): Promise<Metadata> {
  const t = await getTranslations('app');
  // An internal portal: never indexed (19.1).
  return { title: t('title'), robots: { index: false, follow: false } };
}

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="vi">
      <body>
        <NextIntlClientProvider>
          <EnvBanner environment={environmentOf(process.env.HM_ENVIRONMENT)} />
          {children}
        </NextIntlClientProvider>
      </body>
    </html>
  );
}
