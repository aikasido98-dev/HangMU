'use client';

import { useRouter } from 'next/navigation';

import { rememberNext } from '@/lib/journey';

/** "Bắt đầu": keeps the page the visitor was opening, then asks for the number (AUTH-02). */
export function StartButton({ next, label }: { next: string | null; label: string }) {
  const router = useRouter();
  return (
    <button
      type="button"
      className="wide"
      onClick={() => {
        rememberNext(next);
        router.push('/auth/phone');
      }}
    >
      {label}
    </button>
  );
}
