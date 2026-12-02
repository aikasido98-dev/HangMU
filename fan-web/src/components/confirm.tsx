'use client';

/** A question before an action that cannot be taken back (HM-NAV-004: a sheet for a short
 * confirmation; on a laptop it sits in the middle). The safe answer comes first. */
export function Confirm(props: {
  question: string;
  effect?: string;
  cancel: string;
  confirm: string;
  busy?: boolean;
  onCancel: () => void;
  onConfirm: () => void;
}) {
  return (
    <dialog open className="sheet" aria-label={props.question}>
      <p>
        <strong>{props.question}</strong>
      </p>
      {props.effect && <p>{props.effect}</p>}
      <p className="row">
        <button type="button" className="secondary" disabled={props.busy} onClick={props.onCancel}>
          {props.cancel}
        </button>
        <button type="button" disabled={props.busy} onClick={props.onConfirm}>
          {props.confirm}
        </button>
      </p>
    </dialog>
  );
}
