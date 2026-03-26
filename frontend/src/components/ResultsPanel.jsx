/**
 * ResultsPanel.jsx — Display structured notes in tabbed sections.
 *
 * Shows:
 *  - Summary tab
 *  - Key Points tab
 *  - Timestamps tab
 *  - Action Items tab
 *  - Download PDF button
 */

import React, { useState } from 'react';
import axios from 'axios';

const TABS = [
  { key: 'summary', label: '📝 Summary' },
  { key: 'key_points', label: '💡 Key Points' },
  { key: 'timestamps', label: '⏱️ Timestamps' },
  { key: 'action_items', label: '✅ Action Items' },
];

export default function ResultsPanel({ notes }) {
  const [activeTab, setActiveTab] = useState('summary');
  const [downloading, setDownloading] = useState(false);

  if (!notes) return null;

  // Download notes as PDF via the backend API
  const handleDownloadPDF = async () => {
    setDownloading(true);
    try {
      const response = await axios.post(
        '/api/download-pdf',
        { notes, title: 'Video Notes' },
        { responseType: 'blob' }
      );

      // Create a download link
      const blob = new Blob([response.data], { type: 'application/pdf' });
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = 'video_notes.pdf';
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
    } catch (err) {
      console.error('PDF download failed:', err);
      alert('Failed to download PDF. Please try again.');
    }
    setDownloading(false);
  };

  // Render content based on the active tab
  const renderContent = () => {
    switch (activeTab) {
      case 'summary':
        return (
          <div className="result-content">
            <p className="summary-text">{notes.summary || 'No summary available.'}</p>
          </div>
        );

      case 'key_points':
        return (
          <div className="result-content">
            {notes.key_points?.length > 0 ? (
              <ul className="key-points-list">
                {notes.key_points.map((point, i) => (
                  <li key={i} className="key-point-item">
                    <span className="bullet">◆</span>
                    <p>{point}</p>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="summary-text">No key points extracted.</p>
            )}
          </div>
        );

      case 'timestamps':
        return (
          <div className="result-content">
            {notes.timestamps?.length > 0 ? (
              <div className="timestamps-list">
                {notes.timestamps.map((ts, i) => (
                  <div key={i} className="timestamp-item">
                    <span className="timestamp-badge">
                      {typeof ts === 'object' ? ts.time : ts}
                    </span>
                    <p>{typeof ts === 'object' ? ts.description : ''}</p>
                  </div>
                ))}
              </div>
            ) : (
              <p className="summary-text">No timestamps available.</p>
            )}
          </div>
        );

      case 'action_items':
        return (
          <div className="result-content">
            {notes.action_items?.length > 0 ? (
              <ul className="action-items-list">
                {notes.action_items.map((item, i) => (
                  <li key={i} className="action-item">
                    <div className="checkbox" />
                    <p>{item}</p>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="summary-text">No action items found.</p>
            )}
          </div>
        );

      default:
        return null;
    }
  };

  return (
    <div className="glass-card results-section">
      <h2>
        <span className="icon">📋</span>
        Generated Notes
      </h2>

      {/* Tab navigation */}
      <div className="tabs">
        {TABS.map((tab) => (
          <button
            key={tab.key}
            className={`tab-btn ${activeTab === tab.key ? 'active' : ''}`}
            onClick={() => setActiveTab(tab.key)}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* Active tab content */}
      {renderContent()}

      {/* PDF Download button */}
      <div className="bottom-actions">
        <button
          id="download-pdf-btn"
          className="btn btn-secondary btn-sm"
          onClick={handleDownloadPDF}
          disabled={downloading}
        >
          {downloading ? '⏳ Generating PDF...' : '📄 Download as PDF'}
        </button>
      </div>
    </div>
  );
}
