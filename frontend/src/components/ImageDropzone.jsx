import { useRef, useState } from 'react';
import { MAX_SIZE_MB } from '../utils/validateImage.js';
import Icon from './Icon.jsx';

export default function ImageDropzone({ onSelect, onOpenCamera, onError }) {
  const inputRef = useRef(null);
  const [dragging, setDragging] = useState(false);

  function handleDrop(event) {
    event.preventDefault(); // otherwise the browser opens the dropped file
    setDragging(false);
    const { files } = event.dataTransfer;
    if (files.length > 1) onError('Drop one image at a time.');
    else if (files.length === 1) onSelect(files[0]);
  }

  function handleBrowse(event) {
    const file = event.target.files[0];
    event.target.value = ''; // lets the user pick the same file again
    if (file) onSelect(file);
  }

  return (
    <div
      className={dragging ? 'dropzone dragging' : 'dropzone'}
      onDragOver={(event) => { event.preventDefault(); setDragging(true); }}
      onDragLeave={() => setDragging(false)}
      onDrop={handleDrop}
    >
      <Icon name="upload" />
      <h2>Drop a leaf photo here</h2>
      <p>JPG, JPEG or PNG, up to {MAX_SIZE_MB} MB</p>
      <input
        ref={inputRef}
        type="file"
        accept=".jpg,.jpeg,.png"
        aria-label="Choose a leaf image"
        hidden
        onChange={handleBrowse}
      />
      <div className="button-row">
        <button type="button" className="btn btn-primary" onClick={() => inputRef.current.click()}>
          Browse images
        </button>
        <button type="button" className="btn btn-secondary" onClick={onOpenCamera}>
          <Icon name="camera" /> Use camera
        </button>
      </div>
    </div>
  );
}
