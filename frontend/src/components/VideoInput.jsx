/**
 * VideoInput.jsx — Input component for YouTube URL or video upload.
 *
 * Provides:
 *  - Text input for YouTube URL
 *  - Drag-and-drop file upload zone
 *  - "Generate Notes" button
 */

import React, { useState, useRef } from 'react';

export default function VideoInput({ onProcessURL, onProcessFile, isLoading }) {
  const [url, setUrl] = useState('');
  const [selectedFile, setSelectedFile] = useState(null);
  const [dragOver, setDragOver] = useState(false);
  const fileInputRef = useRef(null);

  // Handle YouTube URL submission
  const handleURLSubmit = () => {
    if (url.trim()) {
      onProcessURL(url.trim());
    }
  };

  // Handle file selection via input or drag-and-drop
  const handleFileChange = (e) => {
    const file = e.target.files[0];
    if (file) setSelectedFile(file);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setDragOver(false);
    const file = e.dataTransfer.files[0];
    if (file) setSelectedFile(file);
  };

  const handleUploadSubmit = () => {
    if (selectedFile) {
      onProcessFile(selectedFile);
    }
  };

  // Allow Enter key to submit URL
  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !isLoading) {
      handleURLSubmit();
    }
  };

  return (
    <div className="glass-card input-section">
      <h2>
        <span className="icon">🎬</span>
        Video Input
      </h2>

      {/* YouTube URL input */}
      <div className="input-group">
        <input
          id="youtube-url-input"
          type="text"
          placeholder="Paste a YouTube URL (e.g. https://www.youtube.com/watch?v=...)"
          value={url}
          onChange={(e) => setUrl(e.target.value)}
          onKeyDown={handleKeyDown}
          disabled={isLoading}
        />
        <button
          id="process-url-btn"
          className="btn btn-primary"
          onClick={handleURLSubmit}
          disabled={isLoading || !url.trim()}
        >
          🔗 Process URL
        </button>
      </div>

      <div className="divider-text">— or upload a video file —</div>

      {/* Upload zone with drag-and-drop */}
      <div
        className={`upload-zone ${dragOver ? 'drag-over' : ''}`}
        onClick={() => fileInputRef.current?.click()}
        onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
        onDragLeave={() => setDragOver(false)}
        onDrop={handleDrop}
      >
        <div className="upload-icon">📁</div>
        <p>Drag & drop a video file here, or click to browse</p>
        <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginTop: '0.3rem' }}>
          Supports MP4, AVI, MKV, MOV, WEBM
        </p>
        {selectedFile && (
          <p className="file-name">📎 {selectedFile.name}</p>
        )}
        <input
          ref={fileInputRef}
          type="file"
          accept="video/*,audio/*"
          onChange={handleFileChange}
          style={{ display: 'none' }}
        />
      </div>

      {/* Generate Notes button (for uploaded file) */}
      {selectedFile && (
        <div className="generate-btn-wrapper">
          <button
            id="process-upload-btn"
            className="btn btn-primary"
            onClick={handleUploadSubmit}
            disabled={isLoading}
          >
            ✨ Generate Notes from Upload
          </button>
        </div>
      )}
    </div>
  );
}
