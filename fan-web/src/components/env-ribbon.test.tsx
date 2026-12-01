import { render, screen } from '@testing-library/react';
import { NextIntlClientProvider } from 'next-intl';
import { describe, expect, it } from 'vitest';

import messages from '../../messages/vi.json';
import { EnvRibbon } from './env-ribbon';

function show(environment: string | undefined) {
  return render(
    <NextIntlClientProvider locale="vi" messages={messages}>
      <EnvRibbon environment={environment} />
    </NextIntlClientProvider>,
  );
}

describe('EnvRibbon', () => {
  it('names a test copy, so nobody takes it for the real one', () => {
    show('staging');
    expect(screen.getByRole('note')).toHaveTextContent('STAGING');
  });

  it('stays out of production', () => {
    const { container } = show('production');
    expect(container).toBeEmptyDOMElement();
  });
});
