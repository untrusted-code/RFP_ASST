import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { rfpAPI } from '../services/api';
import UploadModal from './UploadModal';

const Dashboard = () => {
  const [rfps, setRfps] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showUploadModal, setShowUploadModal] = useState(false);
  const navigate = useNavigate();

  useEffect(() => {
    loadRFPs();
  }, []);

  const loadRFPs = async () => {
    try {
      setLoading(true);
      const data = await rfpAPI.list();
      setRfps(data);
    } catch (error) {
      console.error('Error loading RFPs:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (rfpId, filename) => {
    if (!window.confirm(`Are you sure you want to delete "${filename}"?`)) {
      return;
    }

    try {
      await rfpAPI.delete(rfpId);
      await loadRFPs(); // Reload the list
    } catch (error) {
      console.error('Error deleting RFP:', error);
      alert(`Failed to delete RFP: ${error.response?.data?.detail || error.message}`);
    }
  };

  const getStatusBadge = (status) => {
    const badges = {
      uploaded: 'bg-blue-100 text-blue-800',
      processing: 'bg-yellow-100 text-yellow-800 animate-pulse',
      review: 'bg-claude-orange-light text-white',
      completed: 'bg-green-100 text-green-800',
      error: 'bg-red-100 text-red-800',
    };
    return badges[status] || 'bg-gray-100 text-gray-800';
  };

  const getProgressPercentage = (rfp) => {
    if (!rfp.total_questions || rfp.total_questions === 0) return 0;
    return Math.round((rfp.answered_questions / rfp.total_questions) * 100);
  };

  const stats = {
    total: rfps.length,
    inReview: rfps.filter((r) => r.status === 'review').length,
    completed: rfps.filter((r) => r.status === 'completed').length,
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Header with Upload Button */}
      <div className="flex justify-between items-center mb-8">
        <div>
          <h2 className="text-3xl font-serif font-bold text-claude-brown">Dashboard</h2>
          <p className="text-claude-brown opacity-70 mt-1">
            Manage your RFP documents and responses
          </p>
        </div>
        <button
          onClick={() => setShowUploadModal(true)}
          className="bg-claude-orange hover:bg-claude-orange-dark text-white font-semibold py-3 px-6 rounded-lg shadow-md transition-colors"
        >
          + Upload RFP
        </button>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        <div className="bg-white rounded-lg shadow-md p-6 border border-claude-tan">
          <div className="text-4xl font-bold text-claude-orange mb-2">{stats.total}</div>
          <div className="text-claude-brown font-medium">Total RFPs</div>
        </div>
        <div className="bg-white rounded-lg shadow-md p-6 border border-claude-tan">
          <div className="text-4xl font-bold text-yellow-600 mb-2">{stats.inReview}</div>
          <div className="text-claude-brown font-medium">In Review</div>
        </div>
        <div className="bg-white rounded-lg shadow-md p-6 border border-claude-tan">
          <div className="text-4xl font-bold text-green-600 mb-2">{stats.completed}</div>
          <div className="text-claude-brown font-medium">Completed</div>
        </div>
      </div>

      {/* RFP List */}
      <div className="bg-white rounded-lg shadow-md border border-claude-tan">
        <div className="px-6 py-4 border-b border-claude-tan">
          <h3 className="text-xl font-semibold text-claude-brown">Recent RFPs</h3>
        </div>

        {loading ? (
          <div className="px-6 py-12 text-center">
            <div className="inline-block animate-spin rounded-full h-12 w-12 border-4 border-claude-orange border-t-transparent"></div>
            <p className="mt-4 text-claude-brown opacity-70">Loading RFPs...</p>
          </div>
        ) : rfps.length === 0 ? (
          <div className="px-6 py-12 text-center">
            <p className="text-claude-brown opacity-70 mb-4">
              No RFPs uploaded yet. Get started by uploading your first RFP!
            </p>
            <button
              onClick={() => setShowUploadModal(true)}
              className="bg-claude-orange hover:bg-claude-orange-dark text-white font-semibold py-2 px-4 rounded-lg transition-colors"
            >
              Upload Your First RFP
            </button>
          </div>
        ) : (
          <div className="divide-y divide-claude-tan">
            {rfps.map((rfp) => (
              <div
                key={rfp.id}
                className="px-6 py-4 hover:bg-claude-cream transition-colors group"
              >
                <div className="flex items-center justify-between">
                  <div
                    className="flex-1 cursor-pointer"
                    onClick={() => navigate(`/rfp/${rfp.id}`)}
                  >
                    <div className="flex items-center space-x-3">
                      <h4 className="text-lg font-semibold text-claude-brown">
                        {rfp.filename}
                      </h4>
                      <span
                        className={`px-3 py-1 rounded-full text-xs font-medium ${getStatusBadge(
                          rfp.status
                        )}`}
                      >
                        {rfp.status.charAt(0).toUpperCase() + rfp.status.slice(1)}
                      </span>
                    </div>
                    <div className="mt-2 flex items-center space-x-4 text-sm text-claude-brown opacity-70">
                      <span>
                        {rfp.total_questions || 0} questions
                      </span>
                      <span>•</span>
                      <span>
                        Uploaded {new Date(rfp.created_at).toLocaleDateString()}
                      </span>
                      {rfp.llm_provider && (
                        <>
                          <span>•</span>
                          <span>{rfp.llm_provider}</span>
                        </>
                      )}
                    </div>
                  </div>

                  {/* Progress Bar and Actions */}
                  <div className="flex items-center space-x-4">
                    {rfp.total_questions > 0 && (
                      <div className="w-48">
                        <div className="flex items-center justify-between mb-1">
                          <span className="text-sm font-medium text-claude-brown">
                            {getProgressPercentage(rfp)}%
                          </span>
                          <span className="text-xs text-claude-brown opacity-70">
                            {rfp.answered_questions}/{rfp.total_questions}
                          </span>
                        </div>
                        <div className="w-full bg-claude-tan rounded-full h-2">
                          <div
                            className="bg-claude-orange h-2 rounded-full transition-all"
                            style={{ width: `${getProgressPercentage(rfp)}%` }}
                          ></div>
                        </div>
                      </div>
                    )}

                    {/* Delete Button */}
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        handleDelete(rfp.id, rfp.filename);
                      }}
                      className="opacity-0 group-hover:opacity-100 transition-opacity px-3 py-2 text-red-600 hover:bg-red-50 rounded-lg"
                      title="Delete RFP"
                    >
                      <svg
                        className="w-5 h-5"
                        fill="none"
                        stroke="currentColor"
                        viewBox="0 0 24 24"
                      >
                        <path
                          strokeLinecap="round"
                          strokeLinejoin="round"
                          strokeWidth={2}
                          d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"
                        />
                      </svg>
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Upload Modal */}
      {showUploadModal && (
        <UploadModal
          onClose={() => setShowUploadModal(false)}
          onSuccess={() => {
            setShowUploadModal(false);
            loadRFPs();
          }}
        />
      )}
    </div>
  );
};

export default Dashboard;
