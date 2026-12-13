import { useState, useRef } from 'react';
import { Camera, Upload, Atom, X } from 'lucide-react';

export default function App() {
  const [selectedImage, setSelectedImage] = useState(null);
  const [cameraOpen, setCameraOpen] = useState(false);
  const [cameraError, setCameraError] = useState('');

  const fileInputRef = useRef(null);
  const videoRef = useRef(null);
  const streamRef = useRef(null);

  const handleFileChange = (e) => {
    const file = e.target.files?.[0];
    if (file) {
      const url = URL.createObjectURL(file);
      setSelectedImage(url);
    }
  };

  const openCamera = async () => {
    setCameraError('');
    setCameraOpen(true);
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: true });
      streamRef.current = stream;
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
      }
    } catch (err) {
      setCameraError('Could not access camera. Please allow camera permissions or upload a file.');
    }
  };

  const closeCamera = () => {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((track) => track.stop());
      streamRef.current = null;
    }
    setCameraOpen(false);
  };

  const capturePhoto = () => {
    const video = videoRef.current;
    if (!video) return;
    const canvas = document.createElement('canvas');
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    canvas.getContext('2d').drawImage(video, 0, 0);
    setSelectedImage(canvas.toDataURL('image/png'));
    closeCamera();
  };

  return (
    <div className="app-container">
      <div className="bg-glow" />

      {/* Navbar */}
      <nav className="navbar">
        <div className="brand">
          <div className="brand-badge">
            <Atom size={20} color="#fff" />
          </div>
          <span>Real-Time 3D Molecular Analysis</span>
        </div>

        <a
          href="https://github.com/paraleash99/Real-Time-3D-Molecular-Analysis"
          target="_blank"
          rel="noopener noreferrer"
          className="github-link"
          aria-label="View on GitHub"
        >
          <svg width="22" height="22" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
            <path d="M12 0C5.37 0 0 5.37 0 12c0 5.31 3.435 9.795 8.205 11.385.6.105.825-.255.825-.57 0-.285-.015-1.23-.015-2.235-3.015.555-3.795-.735-4.035-1.41-.135-.345-.72-1.41-1.23-1.695-.42-.225-1.02-.78-.015-.795.945-.015 1.62.87 1.845 1.23 1.08 1.815 2.805 1.305 3.495.99.105-.78.42-1.305.765-1.605-2.67-.3-5.46-1.335-5.46-5.925 0-1.305.465-2.385 1.23-3.225-.12-.3-.54-1.53.12-3.18 0 0 1.005-.315 3.3 1.23.96-.27 1.98-.405 3-.405s2.04.135 3 .405c2.295-1.56 3.3-1.23 3.3-1.23.66 1.65.24 2.88.12 3.18.765.84 1.23 1.905 1.23 3.225 0 4.605-2.805 5.625-5.475 5.925.435.375.81 1.095.81 2.22 0 1.605-.015 2.895-.015 3.3 0 .315.225.69.825.57A12.02 12.02 0 0024 12c0-6.63-5.37-12-12-12z" />
          </svg>
        </a>
      </nav>

      {/* Hero Section */}
      <main className="hero">
        <h1>
          See the <span className="gradient-text">Molecular World</span> Behind Every Object
        </h1>
        <p>
          Capture or upload an image of any everyday object to identify its chemical
          composition and explore an interactive 3D molecular model in real time.
        </p>

        {/* Two Main Options */}
        <div className="action-grid">
          <button className="action-card" onClick={openCamera}>
            <div className="action-icon icon-camera">
              <Camera size={26} />
            </div>
            <h3>Open Camera</h3>
            <span>Capture an object live</span>
          </button>

          <button className="action-card" onClick={() => fileInputRef.current?.click()}>
            <div className="action-icon icon-upload">
              <Upload size={26} />
            </div>
            <h3>Add File</h3>
            <span>Upload JPG, PNG, or WebP</span>
          </button>

          <input
            type="file"
            accept="image/*"
            ref={fileInputRef}
            onChange={handleFileChange}
            style={{ display: 'none' }}
          />
        </div>

        {/* Selected Image Preview */}
        {selectedImage && (
          <div className="preview-box">
            <img src={selectedImage} alt="Selected object" />
            <p style={{ fontSize: '0.875rem', color: '#94a3b8' }}>
              Image loaded! Ready to send to your backend for analysis.
            </p>
          </div>
        )}
      </main>

      {/* Camera Modal */}
      {cameraOpen && (
        <div className="modal-overlay">
          <div className="modal-content">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <h3>Camera Capture</h3>
              <button className="btn btn-secondary" onClick={closeCamera} style={{ padding: '0.35rem' }}>
                <X size={18} />
              </button>
            </div>

            {cameraError ? (
              <p style={{ color: '#f87171', margin: '1.5rem 0' }}>{cameraError}</p>
            ) : (
              <video ref={videoRef} autoPlay playsInline className="camera-preview" />
            )}

            <div className="modal-actions">
              {!cameraError && (
                <button className="btn btn-primary" onClick={capturePhoto}>
                  Capture Image
                </button>
              )}
              <button className="btn btn-secondary" onClick={closeCamera}>
                Cancel
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}