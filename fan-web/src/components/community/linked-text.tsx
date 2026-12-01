'use client';

import { useTranslations } from 'next-intl';
import { useState } from 'react';

const URL_PATTERN = /\bhttps?:\/\/[^\s<>"']+[^\s<>"'.,;:!?)\]]/giu;

/** Splits a text into plain parts and links; nothing is ever read as HTML (12 R1, 03 §3.10). */
export function partsOf(text: string): { text: string; href?: string }[] {
  const parts: { text: string; href?: string }[] = [];
  let last = 0;
  for (const match of text.matchAll(URL_PATTERN)) {
    if (match.index > last) parts.push({ text: text.slice(last, match.index) });
    parts.push({ text: match[0], href: match[0] });
    last = match.index + match[0].length;
  }
  if (last < text.length) parts.push({ text: text.slice(last) });
  return parts;
}

/** A post or comment as plain text whose links open only after "Bạn sắp rời Hang MU tới …"
 * (DEC-050). `lines` folds a long text behind "Xem thêm" (ui.feed.card.collapsed_lines). */
export function LinkedText({ text, lines }: { text: string; lines?: number }) {
  const t = useTranslations('community');
  const [leaving, setLeaving] = useState<string | null>(null);
  const [open, setOpen] = useState(false);
  const folded = lines !== undefined && !open;
  const style = folded ? { WebkitLineClamp: lines } : undefined;
  return (
    <>
      <p className={folded ? 'body folded' : 'body'} style={style}>
        {partsOf(text).map((part, index) =>
          part.href ? (
            <a
              key={index}
              href={part.href}
              rel="noopener noreferrer nofollow"
              onClick={(event) => {
                event.preventDefault();
                event.stopPropagation();
                setLeaving(part.href!);
              }}
            >
              {part.text}
            </a>
          ) : (
            part.text
          ),
        )}
      </p>
      {folded && text.split('\n').length + text.length / 60 > lines && (
        <button type="button" className="link" onClick={() => setOpen(true)}>
          {t('seeMore')}
        </button>
      )}
      {leaving && (
        <dialog open className="sheet" aria-label={t('leaveTitle')}>
          <p>{t('leaveApp', { domain: new URL(leaving).hostname })}</p>
          <p className="row">
            <button type="button" className="secondary" onClick={() => setLeaving(null)}>
              {t('stay')}
            </button>
            <button
              type="button"
              onClick={() => {
                window.open(leaving, '_blank', 'noopener,noreferrer');
                setLeaving(null);
              }}
            >
              {t('goOn')}
            </button>
          </p>
        </dialog>
      )}
    </>
  );
}
