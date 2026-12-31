import { useEffect, useRef, useState } from 'react';

function cameraErrorMessage(error) {
  if (error.name === 'NotAllowedError') {
    return 'Camera access was blocked. Allow it in your browser settings, or browse for an image.';
  }
  if (error.name === 'NotFoundError') {
    return 'No camera was found. Browse for an image instead.';
  }
  return 'The camera could not be started. Browse for an image instead.';
}

export default function CameraCapture({ onCapture, onCancel, onError }) {
  const videoRef = useRef(null);
  const [ready, setReady] = useState(false);

  // Start the camera when this component appears and stop it when it disappears.
  useEffect(() => {
    let stream = null;
    let cancelled = false;

    async function start() {
      try {
        // Browsers only provide mediaDevices on localhost or HTTPS pages.
        if (!navigator.mediaDevices) throw new Error('Camera API unavailable');
        const newStream = await navigator.mediaDevices.getUserMedia({
          video: { facingMode: 'environment' }, // back camera on phones
        });
        if (cancelled) {
          // The user closed the camera while the permission prompt was open.
          newStream.getTracks().forEach((track) => track.stop());
          return;
        }
        stream = newStream;
        videoRef.current.srcObject = stream;
      } catch (error) {
        if (!cancelled) onError(cameraErrorMessage(error));
      }
    }
    start();

    return () => {
      cancelled = true;
      if (stream) stream.getTracks().forEach((track) => track.stop());
    };
    // Run once per opening; the parent callbacks do not need to restart the camera.
  }, []);

  // Copy the current video frame to a canvas and turn it into a JPEG file.
  function capture() {
    const video = videoRef.current;
    const canvas = document.createElement('canvas');
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    canvas.getContext('2d').drawImage(video, 0, 0);
    canvas.toBlob((blob) => {
      if (blob) onCapture(new File([blob], 'camera-photo.jpg', { type: 'image/jpeg' }));
      else onError('The photo could not be taken. Try again.');
    }, 'image/jpeg', 0.92);
  }

  return (
    <div className="media-frame">
      <video ref={videoRef} autoPlay playsInline muted onLoadedData={() => setReady(true)} />
      <div className="button-row">
        <button type="button" className="btn btn-primary" onClick={capture} disabled={!ready}>
          {ready ? 'Take photo' : 'Starting camera…'}
        </button>
        <button type="button" className="btn btn-secondary" onClick={onCancel}>Cancel</button>
      </div>
    </div>
  );
}
