/**
 * TranscriptSearch.jsx — Search inside the transcript.
 *
 * Provides a search box to find specific text within the
 * transcript chunks, with highlighted results and timestamps.
 */

import React, { useState } from 'react';
import axios from 'axios';

export default function TranscriptSearch({ isReady }) {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleSearch = async () => {
    const q = query.trim();
    if (!q || loading) return;

    setLoading(true);
    try {
      const response = await axios.post('/api/search-transcript', { query: q });
      setResults(response.data);
    } catch (err) {
      console.error('Search failed:', err);
      setResults({ results: [], count: 0 });
    }
    setLoading(false);
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter') handleSearch();
  };

  // Highlight matching text in the result
  const highlightText = (text, searchQuery) => {
    if (!searchQuery) return text;
    const regex = new RegExp(`(${searchQuery.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')})`, 'gi');
    const parts = text.split(regex);
    return parts.map((part, i) =>
      regex.test(part) ? <mark key={i}>{part}</mark> : part
    );
  };

  // Format seconds to MM:SS
  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };

  return (
    <div className="glass-card search-section">
      <h2>
        <span className="icon">🔍</span>
        Search Transcript
      </h2>

      {!isReady ? (
        <div className="empty-state">
          <div className="empty-icon">📃</div>
          <h3>Process a video first</h3>
          <p>Search will be available after processing a video.</p>
        </div>
      ) : (
        <>
          <div className="chat-input-group">
            <input
              id="search-input"
              type="text"
              placeholder="Search the transcript..."
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyDown={handleKeyDown}
              disabled={loading}
            />
            <button
              id="search-btn"
              className="btn btn-secondary btn-sm"
              onClick={handleSearch}
              disabled={loading || !query.trim()}
            >
              {loading ? '...' : 'Search'}
            </button>
          </div>

          {/* Search results */}
          {results && (
            <div className="search-results">
              <p style={{ color: 'var(--text-muted)', fontSize: '0.8rem', marginBottom: '0.5rem' }}>
                {results.count} result{results.count !== 1 ? 's' : ''} found
              </p>
              {results.results?.map((item, i) => (
                <div key={i} className="search-result-item">
                  <div className="time-range">
                    ⏱ {formatTime(item.start_time)} — {formatTime(item.end_time)}
                  </div>
                  <p>{highlightText(item.text, query)}</p>
                </div>
              ))}
              {results.count === 0 && (
                <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem', textAlign: 'center', padding: '1rem' }}>
                  No matches found for "{query}".
                </p>
              )}
            </div>
          )}
        </>
      )}
    </div>
  );
}
