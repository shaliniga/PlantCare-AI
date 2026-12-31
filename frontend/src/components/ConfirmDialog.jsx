import { useEffect, useRef } from 'react';

// Uses the browser's own <dialog>, which keeps keyboard focus inside and
// closes with the Escape key.
export default function ConfirmDialog({ title, text, confirmLabel, onConfirm, onCancel }) {
  const dialogRef = useRef(null);

  useEffect(() => {
    const dialog = dialogRef.current;
    dialog.showModal();
    return () => dialog.close();
  }, []);

  return (
    <dialog
      ref={dialogRef}
      className="dialog"
      aria-labelledby="dialog-title"
      onCancel={(event) => { event.preventDefault(); onCancel(); }}
    >
      <h2 id="dialog-title">{title}</h2>
      <p>{text}</p>
      <div className="button-row">
        {/* First in the dialog, so it has focus and Enter does not delete. */}
        <button type="button" className="btn btn-secondary" onClick={onCancel}>Cancel</button>
        <button type="button" className="btn btn-danger" onClick={onConfirm}>{confirmLabel}</button>
      </div>
    </dialog>
  );
}
