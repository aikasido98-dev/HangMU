import { render, screen } from '@testing-library/react';
import { NextIntlClientProvider } from 'next-intl';
import { describe, expect, it } from 'vitest';

import messages from '../../messages/vi.json';
import { EnvBanner, environmentOf } from './env-banner';

describe('EnvBanner', () => {
  it('names the environment on every screen (19.5)', () => {
    render(
      <NextIntlClientProvider locale="vi" messages={messages}>
        <EnvBanner environment="production" />
      </NextIntlClientProvider>,
    );
    expect(screen.getByRole('banner')).toHaveTextContent('PRODUCTION');
  });

  it('treats an unknown environment as local, never as production', () => {
    expect(environmentOf('prod')).toBe('local');
    expect(environmentOf(undefined)).toBe('local');
    expect(environmentOf('staging')).toBe('staging');
  });
});
