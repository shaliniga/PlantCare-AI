import { useEffect, useRef, useState } from 'react';
import { predictDisease } from '../api.js';
import CameraCapture from '../components/CameraCapture.jsx';
import DiseaseInfo from '../components/DiseaseInfo.jsx';
import ImageDropzone from '../components/ImageDropzone.jsx';
import Loading from '../components/Loading.jsx';
import PageHeader from '../components/PageHeader.jsx';
import PredictionResult from '../components/PredictionResult.jsx';
import { validateImage } from '../utils/validateImage.js';

export default function Detect() {
  const [image, setImage] = useState(null); // { file, url } or null
  const [cameraOpen, setCameraOpen] = useState(false);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const urlRef = useRef(null);
  const requestRef = useRef(null); // the running request, so it can be cancelled

  // A preview URL keeps the image in memory until it is released.
  function releasePreview() {
    if (urlRef.current) URL.revokeObjectURL(urlRef.current);
    urlRef.current = null;
  }
  // Clean up when leaving the page.
  useEffect(() => () => {
    requestRef.current?.abort();
    releasePreview();
  }, []);

  function reset() {
    requestRef.current?.abort();
    releasePreview();
    setImage(null);
    setCameraOpen(false);
    setError('');
    setLoading(false);
    setResult(null);
  }

  function showError(message) {
    reset();
    setError(message);
  }

  function selectFile(file) {
    const problem = validateImage(file);
    if (problem) {
      showError(problem);
      return;
    }
    reset();
    urlRef.current = URL.createObjectURL(file);
    setImage({ file, url: urlRef.current });
  }

  async function detect() {
    const controller = new AbortController();
    requestRef.current = controller;
    setError('');
    setLoading(true);
    try {
      const data = await predictDisease(image.file, controller.signal);
      if (!controller.signal.aborted) setResult(data);
    } catch (problem) {
      // Keep the image, so the user can simply try again.
      if (!controller.signal.aborted) setError(problem.message);
    } finally {
      // After a cancel, reset() has already updated the page.
      if (!controller.signal.aborted) setLoading(false);
    }
  }

  let content;
  if (cameraOpen) {
    content = (
      <CameraCapture onCapture={selectFile} onCancel={reset} onError={showError} />
    );
  } else if (image) {
    content = (
      <div className="media-frame">
        <img
          src={image.url}
          alt="Selected leaf"
          onError={() => showError('This image could not be opened. It may be damaged. Choose another one.')}
        />
        <p className="file-name">
          {image.file.name} ({(image.file.size / 1024 / 1024).toFixed(2)} MB)
        </p>
        <div className="button-row">
          {!result && (
            <button type="button" className="btn btn-primary" onClick={detect} disabled={loading}>
              {loading ? 'Checking…' : 'Detect disease'}
            </button>
          )}
          <button type="button" className="btn btn-secondary" onClick={reset}>
            {result ? 'Check another leaf' : 'Clear'}
          </button>
        </div>
      </div>
    );
  } else {
    content = (
      <ImageDropzone
        onSelect={selectFile}
        onOpenCamera={() => { reset(); setCameraOpen(true); }}
        onError={showError}
      />
    );
  }

  return (
    <div className="container page">
      <PageHeader title="Detect a disease">
        Add a photo of one tomato, potato or bell pepper leaf.
      </PageHeader>
      <div className="detect-layout">
        <section className="card" aria-label="Leaf image">
          {error && <p className="alert alert-error" role="alert">{error}</p>}
          {content}
          {/* Always present, so screen readers announce the change. */}
          <div role="status">
            {loading && (
              <Loading>Checking the leaf. The first check takes a few seconds longer.</Loading>
            )}
          </div>
        </section>
        {result ? <PredictionResult result={result} /> : (
          <aside className="card card-tint">
            <h2>For a better result</h2>
            <ul className="bullet-list">
              <li>Photograph one leaf at a time.</li>
              <li>Lay the leaf on a plain background, in even daylight. Photos of leaves still on the plant are often misread.</li>
              <li>Keep the leaf in focus and fill most of the frame.</li>
            </ul>
            <h2>About confidence</h2>
            <p>
              Confidence shows how strongly the model prefers its answer. It does not
              guarantee that the answer is correct. Photos that do not look like a supported
              leaf are rejected, but this check can make mistakes too.
            </p>
          </aside>
        )}
      </div>
      {result?.prediction && (
        <section className="card result-info">
          <h2>{result.prediction.is_healthy ? 'Care' : `About ${result.prediction.name}`}</h2>
          <DiseaseInfo disease={result.prediction} />
        </section>
      )}
    </div>
  );
}
