import { useEffect, useRef } from 'react';
import { Link } from 'react-router-dom';
import { formatPercent } from '../utils/format.js';

export default function PredictionResult({ result }) {
  const { supported_leaf: supportedLeaf, uncertain, confidence, threshold, prediction, saved } = result;
  const headingRef = useRef(null);

  // Move keyboard and screen reader users to the new result.
  useEffect(() => headingRef.current.focus(), []);

  if (!supportedLeaf) {
    return (
      <section className="card result" aria-label="Detection result">
        <span className="tag tag-disease">Not recognised</span>
        <h2 ref={headingRef} tabIndex={-1}>No supported leaf found</h2>
        <p>
          This does not look like a tomato, potato or bell pepper leaf, so no disease was
          checked and nothing was saved.
        </p>
        <p className="muted">
          If it is one of these plants, photograph a single leaf up close, in focus and in
          even daylight.
        </p>
      </section>
    );
  }

  return (
    <section className="card result" aria-label="Detection result">
      {uncertain ? (
        <>
          <span className="tag tag-disease">Uncertain</span>
          <h2 ref={headingRef} tabIndex={-1}>No reliable result</h2>
          <p>
            The model is not sure enough to name a disease. Try a sharper photo of one leaf
            on a plain background.
          </p>
        </>
      ) : (
        <>
          <span className={prediction.is_healthy ? 'tag tag-healthy' : 'tag tag-disease'}>
            {prediction.is_healthy ? 'Healthy' : 'Diseased'}
          </span>
          <h2 ref={headingRef} tabIndex={-1}>
            {prediction.is_healthy ? 'No disease detected' : prediction.name}
          </h2>
          <p>Plant: <strong>{prediction.plant}</strong></p>
        </>
      )}

      <div className="confidence">
        <span id="confidence-label">Model confidence</span>
        <strong>{formatPercent(confidence)}</strong>
        <progress value={confidence} max="1" aria-labelledby="confidence-label" />
      </div>
      {uncertain && (
        <p className="muted">Results below {formatPercent(threshold)} are treated as uncertain and are not saved.</p>
      )}

      <p className="muted">
        Confidence is not a guarantee. The model knows only tomato, potato and bell pepper
        leaves, and leaves of similar plants can still be mistaken for them.
      </p>
      {!uncertain && (saved
        ? <p>Saved to your <Link to="/history">history</Link>.</p>
        : <p className="alert alert-error">This result could not be saved to your history.</p>
      )}
    </section>
  );
}
