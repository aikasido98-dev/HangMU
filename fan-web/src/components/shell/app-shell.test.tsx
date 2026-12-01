import { render, screen } from '@testing-library/react';
import { NextIntlClientProvider } from 'next-intl';
import { describe, expect, it, vi } from 'vitest';

import messages from '../../../messages/vi.json';
import { AppShell } from './app-shell';

vi.mock('next/navigation', () => ({
  usePathname: () => '/community',
  useRouter: () => ({ push: vi.fn() }),
}));

describe('AppShell (ADR-013 item 4, P-E E.1)', () => {
  it('shows the name with "Mạng xã hội" and the tabs that exist, in the order of DEC-016', () => {
    render(
      <NextIntlClientProvider locale="vi" messages={messages}>
        <AppShell>
          <p>nội dung</p>
        </AppShell>
      </NextIntlClientProvider>,
    );
    expect(screen.getByText('Mạng xã hội')).toBeInTheDocument(); // HM-LEGAL-009
    const tabs = screen.getAllByRole('link').filter((link) => link.closest('nav'));
    expect(tabs.map((tab) => tab.textContent)).toEqual(['Trang chủ', 'Cộng đồng', 'Hồ sơ']);
    expect(screen.getByRole('link', { name: 'Cộng đồng' })).toHaveAttribute('aria-current', 'page');
  });
});
