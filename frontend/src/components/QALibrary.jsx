import React, { useState, useEffect } from 'react';
import { qaAPI } from '../services/api';

const QALibrary = () => {
  const [entries, setEntries] = useState([]);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [category, setCategory] = useState('');
  const [searchTerm, setSearchTerm] = useState('');
  const [showUploadModal, setShowUploadModal] = useState(false);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      setLoading(true);
      const [entriesData, statsData] = await Promise.all([
        qaAPI.list({ limit: 100 }),
        qaAPI.getStats(),
      ]);
      setEntries(entriesData.entries || []);
      setStats(statsData);
    } catch (error) {
      console.error('Error loading Q&A library:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleUploadCSV = async (file) => {
    try {
      await qaAPI.uploadCSV(file, true);
      alert('Q&A library uploaded successfully!');
      setShowUploadModal(false);
      loadData();
    } catch (error) {
      console.error('Error uploading CSV:', error);
      alert('Failed to upload CSV: ' + (error.response?.data?.detail || error.message));
    }
  };

  const filteredEntries = entries.filter((entry) => {
    if (category && entry.category !== category) return false;
    if (
      searchTerm &&
      !entry.question.toLowerCase().includes(searchTerm.toLowerCase()) &&
      !entry.answer.toLowerCase().includes(searchTerm.toLowerCase())
    ) {
      return false;
    }
    return true;
  });

  const categories = stats ? Object.keys(stats.categories) : [];

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Header */}
      <div className="flex justify-between items-center mb-8">
        <div>
          <h2 className="text-3xl font-serif font-bold text-claude-brown">Q&A Library</h2>
          <p className="text-claude-brown opacity-70 mt-1">
            Manage your organization's approved answers
          </p>
        </div>
        <button
          onClick={() => setShowUploadModal(true)}
          className="bg-claude-orange hover:bg-claude-orange-dark text-white font-semibold py-3 px-6 rounded-lg shadow-md transition-colors"
        >
          Upload CSV
        </button>
      </div>

      {/* Stats Cards */}
      {stats && (
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
          <div className="bg-white rounded-lg shadow-md p-6 border border-claude-tan">
            <div className="text-3xl font-bold text-claude-orange mb-2">
              {stats.total_entries}
            </div>
            <div className="text-claude-brown font-medium">Total Entries</div>
          </div>
          {Object.entries(stats.categories)
            .slice(0, 3)
            .map(([cat, count]) => (
              <div key={cat} className="bg-white rounded-lg shadow-md p-6 border border-claude-tan">
                <div className="text-3xl font-bold text-claude-brown mb-2">{count}</div>
                <div className="text-claude-brown font-medium capitalize">{cat}</div>
              </div>
            ))}
        </div>
      )}

      {/* Filters and Search */}
      <div className="bg-white rounded-lg shadow-md p-4 mb-6 border border-claude-tan">
        <div className="flex flex-wrap gap-4 items-center">
          <select
            value={category}
            onChange={(e) => setCategory(e.target.value)}
            className="px-4 py-2 border border-claude-tan rounded-lg focus:outline-none focus:ring-2 focus:ring-claude-orange"
          >
            <option value="">All Categories</option>
            {categories.map((cat) => (
              <option key={cat} value={cat}>
                {cat}
              </option>
            ))}
          </select>
          <input
            type="text"
            placeholder="Search questions or answers..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="flex-1 min-w-[200px] px-4 py-2 border border-claude-tan rounded-lg focus:outline-none focus:ring-2 focus:ring-claude-orange"
          />
        </div>
      </div>

      {/* Q&A List */}
      <div className="bg-white rounded-lg shadow-md border border-claude-tan">
        <div className="px-6 py-4 border-b border-claude-tan">
          <h3 className="text-xl font-semibold text-claude-brown">
            {filteredEntries.length} {filteredEntries.length === 1 ? 'Entry' : 'Entries'}
          </h3>
        </div>

        {loading ? (
          <div className="px-6 py-12 text-center">
            <div className="inline-block animate-spin rounded-full h-12 w-12 border-4 border-claude-orange border-t-transparent"></div>
            <p className="mt-4 text-claude-brown opacity-70">Loading Q&A library...</p>
          </div>
        ) : filteredEntries.length === 0 ? (
          <div className="px-6 py-12 text-center">
            <p className="text-claude-brown opacity-70">No Q&A entries found.</p>
          </div>
        ) : (
          <div className="divide-y divide-claude-tan max-h-[600px] overflow-y-auto scrollbar-claude">
            {filteredEntries.map((entry) => (
              <div key={entry.id} className="px-6 py-4 hover:bg-claude-cream transition-colors">
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <div className="flex items-center space-x-3 mb-2">
                      <span className="text-xs font-semibold text-claude-brown opacity-50">
                        #{entry.id}
                      </span>
                      {entry.category && (
                        <span className="px-2 py-1 bg-claude-tan text-claude-brown text-xs rounded-full">
                          {entry.category}
                        </span>
                      )}
                    </div>
                    <h4 className="text-base font-semibold text-claude-brown mb-2">
                      {entry.question}
                    </h4>
                    <p className="text-sm text-claude-brown opacity-70 line-clamp-2">
                      {entry.answer}
                    </p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Upload Modal */}
      {showUploadModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg shadow-xl max-w-md w-full mx-4">
            <div className="px-6 py-4 border-b border-claude-tan flex items-center justify-between">
              <h3 className="text-xl font-semibold text-claude-brown">Upload Q&A Library CSV</h3>
              <button
                onClick={() => setShowUploadModal(false)}
                className="text-claude-brown hover:text-claude-orange transition-colors"
              >
                <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M6 18L18 6M6 6l12 12"
                  />
                </svg>
              </button>
            </div>

            <div className="px-6 py-4">
              <p className="text-sm text-claude-brown mb-4">
                Upload a CSV file with columns: <strong>question</strong>, <strong>answer</strong>, and optionally <strong>category</strong>.
              </p>
              <p className="text-sm text-red-600 mb-4">
                ⚠️ This will replace all existing Q&A entries.
              </p>
              <input
                type="file"
                accept=".csv"
                onChange={(e) => {
                  if (e.target.files && e.target.files[0]) {
                    handleUploadCSV(e.target.files[0]);
                  }
                }}
                className="w-full px-4 py-2 border border-claude-tan rounded-lg"
              />
            </div>

            <div className="px-6 py-4 border-t border-claude-tan flex justify-end">
              <button
                onClick={() => setShowUploadModal(false)}
                className="px-4 py-2 text-claude-brown hover:bg-claude-tan rounded-lg transition-colors"
              >
                Cancel
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default QALibrary;
