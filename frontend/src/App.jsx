/**
 * App.jsx — Main application component for Video Note Extractor.
 *
 * Orchestrates the full UI:
 *  - Video input (URL or upload)
 *  - Loading state with pipeline step indicators
 *  - Results display (tabbed notes)
 *  - Chat with video (RAG)
 *  - Transcript search
 */

import React, { useState } from 'react';
import axios from 'axios';
import VideoInput from './components/VideoInput';
import ResultsPanel from './components/ResultsPanel';
import ChatPanel from './components/ChatPanel';
import TranscriptSearch from './components/TranscriptSearch';

// Pipeline step messages shown during processing
const PIPELINE_STEPS = [
  '🎵 Extracting audio from video...',
  '🗣️ Transcribing speech to text (this may take a while)...',
  '✂️ Chunking transcript and creating embeddings...',
  '🤖 Generating structured notes with Gemini AI...',
];

export default function App() {
  // ---------- State ----------
  const [notes, setNotes] = useState(null);           // Generated notes object
  const [transcript, setTranscript] = useState('');    // Full transcript text
  const [loading, setLoading] = useState(false);       // Processing in progress
  const [error, setError] = useState('');              // Error message
  const [pipelineStep, setPipelineStep] = useState(0); // Current step index
  const [stats, setStats] = useState(null);            // Processing stats

  // ---------- Pipeline Step Simulation ----------
  // Since the backend runs the full pipeline in one request,
  // we simulate step progression for better UX.
  const simulateSteps = () => {
    setPipelineStep(0);
    let step = 0;
    const interval = setInterval(() => {
      step++;
      if (step < PIPELINE_STEPS.length) {
        setPipelineStep(step);
      } else {
        clearInterval(interval);
      }
    }, 8000); // Advance every 8 seconds
    return interval;
  };

  // ---------- Process YouTube URL ----------
  const handleProcessURL = async (url) => {
    setLoading(true);
    setError('');
    setNotes(null);
    setStats(null);

    const stepInterval = simulateSteps();

    try {
      const response = await axios.post('/api/process-url', { url });
      const data = response.data;

      setNotes(data.notes);
      setTranscript(data.transcript);
      setStats({
        segments: data.segment_count,
        chunks: data.chunk_count,
      });
    } catch (err) {
      const detail = err.response?.data?.detail || err.message || 'An error occurred.';
      setError(detail);
    }

    clearInterval(stepInterval);
    setLoading(false);
  };

  // ---------- Process Uploaded File ----------
  const handleProcessFile = async (file) => {
    setLoading(true);
    setError('');
    setNotes(null);
    setStats(null);

    const stepInterval = simulateSteps();

    try {
      const formData = new FormData();
      formData.append('file', file);

      const response = await axios.post('/api/process-upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      const data = response.data;

      setNotes(data.notes);
      setTranscript(data.transcript);
      setStats({
        segments: data.segment_count,
        chunks: data.chunk_count,
      });
    } catch (err) {
      const detail = err.response?.data?.detail || err.message || 'An error occurred.';
      setError(detail);
    }

    clearInterval(stepInterval);
    setLoading(false);
  };

  // ---------- Render ----------
  return (
    <div className="app-container">
      {/* Header */}
      <header className="app-header">
        <h1>Video Note Extractor</h1>
        <p>Transform any video into structured notes, key points, timestamps & action items — powered by AI.</p>
      </header>

      {/* Video Input */}
      <VideoInput
        onProcessURL={handleProcessURL}
        onProcessFile={handleProcessFile}
        isLoading={loading}
      />

      {/* Error display */}
      {error && (
        <div className="error-message">
          ⚠️ <strong>Error:</strong> {error}
        </div>
      )}

      {/* Loading state */}
      {loading && (
        <div className="glass-card">
          <div className="spinner-overlay">
            <div className="spinner" />
            <div className="spinner-text">
              <span className="spinner-step">{PIPELINE_STEPS[pipelineStep]}</span>
              <br />
              <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginTop: '0.5rem', display: 'block' }}>
                This may take a few minutes for longer videos.
              </span>
            </div>
          </div>
        </div>
      )}

      {/* Processing stats */}
      {stats && !loading && (
        <div style={{
          display: 'flex',
          justifyContent: 'center',
          gap: '2rem',
          marginBottom: '1rem',
          animation: 'fadeIn 0.4s ease-out',
        }}>
          <div style={{ textAlign: 'center' }}>
            <span style={{ color: 'var(--accent-primary)', fontWeight: 700, fontSize: '1.5rem' }}>
              {stats.segments}
            </span>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.8rem' }}>Segments</p>
          </div>
          <div style={{ textAlign: 'center' }}>
            <span style={{ color: 'var(--accent-secondary)', fontWeight: 700, fontSize: '1.5rem' }}>
              {stats.chunks}
            </span>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.8rem' }}>Chunks</p>
          </div>
        </div>
      )}

      {/* Results */}
      {notes && !loading && <ResultsPanel notes={notes} />}

      {/* Chat & Search panels (side by side) */}
      {!loading && (
        <div className="secondary-panels">
          <ChatPanel isReady={!!notes} />
          <TranscriptSearch isReady={!!notes} />
        </div>
      )}

      {/* Empty state when no video has been processed */}
      {!notes && !loading && !error && (
        <div className="glass-card">
          <div className="empty-state">
            <div className="empty-icon">🎬</div>
            <h3>No video processed yet</h3>
            <p>Paste a YouTube URL or upload a video file above to get started.</p>
          </div>
        </div>
      )}
    </div>
  );
}
