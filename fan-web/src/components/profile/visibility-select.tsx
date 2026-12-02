'use client';

import { Visibility } from '@hangmu/api-client/model/visibility';
import { useTranslations } from 'next-intl';

const LEVELS = Object.values(Visibility);

/** Who sees a field (HM-PROF-101): every signed-in member, my followers, or only me. There is no
 * public web surface (DEC-014 as changed by CR-295), so "Mọi người" never means visitors. */
export function VisibilitySelect(props: {
  label: string;
  value: Visibility;
  disabled?: boolean;
  onChange: (value: Visibility) => void;
}) {
  const t = useTranslations('privacy');
  return (
    <label className="visibility">
      <span className="muted small">{props.label}</span>
      <select
        value={props.value}
        disabled={props.disabled}
        onChange={(event) => props.onChange(event.target.value as Visibility)}
      >
        {LEVELS.map((level) => (
          <option key={level} value={level}>
            {t(`level_${level}`)}
          </option>
        ))}
      </select>
    </label>
  );
}
