import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { rfpAPI } from '../services/api';
import QuestionCard from './QuestionCard';

const ReviewInterface = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [rfp, setRfp] = useState(null);
  const [questions, setQuestions] = useState([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [hasUnsavedChanges, setHasUnsavedChanges] = useState(false);
  const [filter, setFilter] = useState('all');
  const [searchTerm, setSearchTerm] = useState('');
  const [viewMode, setViewMode] = useState('gallery'); // 'gallery' or 'single'
  const [completing, setCompleting] = useState(false);

  useEffect(() => {
    loadRFP();
  }, [id]);

  const loadRFP = async () => {
    try {
      setLoading(true);
      const data = await rfpAPI.get(id);
      setRfp(data);
      setQuestions(data.questions || []);
    } catch (error) {
      console.error('Error loading RFP:', error);
    } finally {
      setLoading(false);
    }
  };

  const currentQuestion = questions[currentIndex];

  const getConfidenceColor = (confidence) => {
    if (!confidence) return 'gray';
    if (confidence >= 90) return 'green';
    if (confidence >= 70) return 'yellow';
    return 'red';
  };

  const getConfidenceBadge = (confidence) => {
    const color = getConfidenceColor(confidence);
    const colors = {
      green: 'bg-green-100 text-green-800',
      yellow: 'bg-yellow-100 text-yellow-800',
      red: 'bg-red-100 text-red-800',
      gray: 'bg-gray-100 text-gray-800',
    };
    return colors[color];
  };

  const handleAnswerUpdate = async (updates) => {
    if (!currentQuestion) return;

    try {
      setSaving(true);
      console.log('Updating question:', currentQuestion.id, 'with:', updates);
      const response = await rfpAPI.updateQuestion(id, currentQuestion.id, updates);
      console.log('Update response:', response);

      // Update local state
      const updatedQuestions = [...questions];
      updatedQuestions[currentIndex] = {
        ...updatedQuestions[currentIndex],
        ...updates,
        user_edited: true,
      };
      setQuestions(updatedQuestions);
      setHasUnsavedChanges(false);
    } catch (error) {
      console.error('Error updating question:', error);
      console.error('Error response:', error.response?.data);
      // Only show alert if it's not a navigation interruption
      if (error.message !== 'Network Error') {
        alert(`Failed to save changes: ${error.response?.data?.detail || error.message}`);
      }
    } finally {
      setSaving(false);
    }
  };

  const handleNext = () => {
    if (currentIndex < questions.length - 1) {
      setCurrentIndex(currentIndex + 1);
      setHasUnsavedChanges(false);
    }
  };

  const handlePrevious = () => {
    if (currentIndex > 0) {
      setCurrentIndex(currentIndex - 1);
      setHasUnsavedChanges(false);
    }
  };

  const handleCardSelect = (index) => {
    setCurrentIndex(index);
    setViewMode('single');
    setHasUnsavedChanges(false);
  };

  const handleQuickUpdate = async (questionIndex, updates) => {
    try {
      const question = questions[questionIndex];
      await rfpAPI.updateQuestion(id, question.id, updates);

      // Update local state
      const updatedQuestions = [...questions];
      updatedQuestions[questionIndex] = {
        ...updatedQuestions[questionIndex],
        ...updates,
      };
      setQuestions(updatedQuestions);
    } catch (error) {
      console.error('Error updating question:', error);
      alert(`Failed to update: ${error.response?.data?.detail || error.message}`);
    }
  };

  const handleMarkComplete = async () => {
    const unansweredCount = questions.filter(q => !q.answer).length;
    const needsReviewCount = questions.filter(q => q.status === 'needs_research').length;

    let confirmMessage = `Are you sure you want to mark this RFP as complete?`;
    if (unansweredCount > 0) {
      confirmMessage += `\n\n${unansweredCount} question(s) are still unanswered.`;
    }
    if (needsReviewCount > 0) {
      confirmMessage += `\n${needsReviewCount} question(s) are marked as "Needs Research".`;
    }

    if (!window.confirm(confirmMessage)) {
      return;
    }

    try {
      setCompleting(true);
      // Update RFP status to completed
      await rfpAPI.updateStatus(id, 'completed');

      // Navigate back to dashboard
      navigate('/');
    } catch (error) {
      console.error('Error marking RFP as complete:', error);
      alert(`Failed to mark as complete: ${error.response?.data?.detail || error.message}`);
      setCompleting(false);
    }
  };

  const filteredQuestions = questions.filter((q) => {
    // Apply filter
    if (filter === 'approved' && q.status !== 'approved') return false;
    if (filter === 'needs-review' && q.status === 'approved') return false;
    // 'all' shows everything

    // Apply search
    if (searchTerm && !q.text.toLowerCase().includes(searchTerm.toLowerCase())) {
      return false;
    }

    return true;
  });

  const progress = questions.filter((q) => q.answer).length;
  const progressPercent = questions.length > 0 ? Math.round((progress / questions.length) * 100) : 0;

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="text-center">
          <div className="inline-block animate-spin rounded-full h-12 w-12 border-4 border-claude-orange border-t-transparent"></div>
          <p className="mt-4 text-claude-brown">Loading RFP...</p>
        </div>
      </div>
    );
  }

  if (!rfp || questions.length === 0) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-8">
        <div className="text-center">
          <p className="text-claude-brown mb-4">No questions found in this RFP.</p>
          <button
            onClick={() => navigate('/')}
            className="bg-claude-orange text-white px-4 py-2 rounded-lg"
          >
            Back to Dashboard
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Header */}
      <div className="mb-6">
        <div className="flex items-center justify-between">
          <div>
            <button
              onClick={() => navigate('/')}
              className="text-claude-orange hover:underline mb-2 flex items-center"
            >
              ← Back to Dashboard
            </button>
            <h2 className="text-3xl font-serif font-bold text-claude-brown">
              {rfp.filename}
            </h2>
          </div>
          <div className="flex items-center space-x-3">
            {/* View Toggle */}
            <div className="flex bg-claude-tan rounded-lg p-1">
              <button
                onClick={() => setViewMode('gallery')}
                className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                  viewMode === 'gallery'
                    ? 'bg-claude-orange text-white'
                    : 'text-claude-brown hover:bg-claude-cream'
                }`}
              >
                Card View
              </button>
              <button
                onClick={() => setViewMode('single')}
                className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                  viewMode === 'single'
                    ? 'bg-claude-orange text-white'
                    : 'text-claude-brown hover:bg-claude-cream'
                }`}
              >
                Single View
              </button>
            </div>
            <button
              onClick={handleMarkComplete}
              disabled={completing}
              className="bg-green-600 hover:bg-green-700 text-white px-6 py-2 rounded-lg transition-colors font-semibold disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {completing ? 'Completing...' : 'Mark Complete'}
            </button>
          </div>
        </div>
      </div>

      {/* Progress Bar */}
      <div className="bg-white rounded-lg shadow-md p-4 mb-6 border border-claude-tan">
        <div className="flex items-center justify-between mb-2">
          <span className="text-sm font-medium text-claude-brown">
            Progress: {progress}/{questions.length} answered ({progressPercent}%)
          </span>
        </div>
        <div className="w-full bg-claude-tan rounded-full h-3">
          <div
            className="bg-claude-orange h-3 rounded-full transition-all"
            style={{ width: `${progressPercent}%` }}
          ></div>
        </div>
      </div>

      {/* Filters and Search - Only show in gallery view */}
      {viewMode === 'gallery' && (
        <div className="bg-white rounded-lg shadow-md p-4 mb-6 border border-claude-tan">
          <div className="flex flex-wrap gap-4 items-center">
            <div className="flex space-x-2">
              <button
                onClick={() => setFilter('all')}
                className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                  filter === 'all'
                    ? 'bg-claude-orange text-white'
                    : 'bg-claude-tan text-claude-brown hover:bg-claude-orange hover:text-white'
                }`}
              >
                All
              </button>
              <button
                onClick={() => setFilter('approved')}
                className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                  filter === 'approved'
                    ? 'bg-claude-orange text-white'
                    : 'bg-claude-tan text-claude-brown hover:bg-claude-orange hover:text-white'
                }`}
              >
                Approved
              </button>
              <button
                onClick={() => setFilter('needs-review')}
                className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                  filter === 'needs-review'
                    ? 'bg-claude-orange text-white'
                    : 'bg-claude-tan text-claude-brown hover:bg-claude-orange hover:text-white'
                }`}
              >
                Needs Review
              </button>
            </div>
            <input
              type="text"
              placeholder="Search questions..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="flex-1 min-w-[200px] px-4 py-2 border border-claude-tan rounded-lg focus:outline-none focus:ring-2 focus:ring-claude-orange"
            />
          </div>
        </div>
      )}

      {/* Card Gallery View */}
      {viewMode === 'gallery' && (
        <div className="grid grid-cols-2 gap-4">
          {filteredQuestions.length === 0 ? (
            <div className="col-span-2 text-center py-12">
              <p className="text-claude-brown opacity-70">No questions match the current filter.</p>
            </div>
          ) : (
            filteredQuestions.map((question, idx) => (
              <QuestionCard
                key={question.id}
                question={question}
                index={questions.indexOf(question)}
                onSelect={handleCardSelect}
                onUpdate={(updates) => handleQuickUpdate(questions.indexOf(question), updates)}
              />
            ))
          )}
        </div>
      )}

      {/* Single Question Review View */}
      {viewMode === 'single' && currentQuestion && (
        <div className="bg-white rounded-lg shadow-lg border border-claude-tan">
          {/* Question Header */}
          <div className="px-6 py-4 border-b border-claude-tan bg-claude-cream">
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-3">
                <span className="text-lg font-semibold text-claude-brown">
                  Question {currentIndex + 1}/{questions.length}
                </span>
                {currentQuestion.confidence && (
                  <span
                    className={`px-3 py-1 rounded-full text-xs font-medium ${getConfidenceBadge(
                      currentQuestion.confidence
                    )}`}
                  >
                    {currentQuestion.confidence}% confidence
                  </span>
                )}
              </div>
              {currentQuestion.location?.section && (
                <span className="text-sm text-claude-brown opacity-70">
                  Section: {currentQuestion.location.section}
                </span>
              )}
            </div>
          </div>

          {/* Question Text */}
          <div className="px-6 py-6">
            <div className="bg-claude-cream rounded-lg p-4 mb-6">
              <p className="text-lg text-claude-brown font-medium">{currentQuestion.text}</p>
              {currentQuestion.context && (
                <p className="text-sm text-claude-brown opacity-70 mt-2">
                  Context: {currentQuestion.context}
                </p>
              )}
            </div>

            {/* Answer Section */}
            <div>
              <div className="flex items-center justify-between mb-2">
                <label className="block text-sm font-medium text-claude-brown">
                  Answer:
                  {currentQuestion.qa_library_id && (
                    <span className="ml-2 text-claude-orange">
                      (from Q&A Library #{currentQuestion.qa_library_id})
                    </span>
                  )}
                </label>
                <div className="flex space-x-2">
                  <button
                    onClick={() => {
                      const answer = prompt('Enter new answer:', currentQuestion.answer || '');
                      if (answer !== null) {
                        handleAnswerUpdate({ answer, status: 'user_provided' });
                      }
                    }}
                    className="text-sm text-claude-orange hover:underline"
                  >
                    Edit
                  </button>
                  <button
                    onClick={() => handleAnswerUpdate({ answer: null, status: 'pending' })}
                    className="text-sm text-red-600 hover:underline"
                  >
                    Clear
                  </button>
                </div>
              </div>
              <textarea
                value={currentQuestion.answer || ''}
                onChange={(e) => {
                  const updatedQuestions = [...questions];
                  updatedQuestions[currentIndex].answer = e.target.value;
                  setQuestions(updatedQuestions);
                  setHasUnsavedChanges(true);
                }}
                onBlur={async () => {
                  if (currentQuestion.answer && hasUnsavedChanges) {
                    try {
                      await handleAnswerUpdate({ answer: currentQuestion.answer });
                      setHasUnsavedChanges(false);
                    } catch (error) {
                      // Silently fail on navigation - user is leaving anyway
                      console.log('Save interrupted by navigation');
                    }
                  }
                }}
                className="w-full px-4 py-3 border border-claude-tan rounded-lg focus:outline-none focus:ring-2 focus:ring-claude-orange min-h-[150px] font-sans"
                placeholder="No answer yet..."
              />
            </div>

            {/* Status */}
            <div className="mt-4">
              <span className="text-sm text-claude-brown opacity-70">
                Status:{' '}
                <span className="font-medium">
                  {currentQuestion.status || 'pending'}
                  {currentQuestion.user_edited && ' (edited)'}
                </span>
              </span>
            </div>

            {/* Save Indicator */}
            <div className="mt-4 flex items-center space-x-2">
              {saving && (
                <div className="text-sm text-claude-orange flex items-center">
                  <div className="animate-spin rounded-full h-3 w-3 border-2 border-claude-orange border-t-transparent mr-2"></div>
                  Saving...
                </div>
              )}
              {hasUnsavedChanges && !saving && (
                <div className="text-sm text-yellow-600">Unsaved changes</div>
              )}
              {!hasUnsavedChanges && !saving && currentQuestion.user_edited && (
                <div className="text-sm text-green-600">✓ Saved</div>
              )}
            </div>
          </div>

          {/* Navigation Footer */}
          <div className="px-6 py-4 border-t border-claude-tan bg-claude-cream flex justify-between items-center">
            <div className="flex space-x-3">
              <button
                onClick={() => handleAnswerUpdate({ status: 'approved' })}
                className="px-4 py-2 bg-green-600 hover:bg-green-700 text-white rounded-lg transition-colors"
              >
                Mark as Approved
              </button>
              <button
                onClick={() => handleAnswerUpdate({ status: 'needs_research' })}
                className="px-4 py-2 bg-yellow-600 hover:bg-yellow-700 text-white rounded-lg transition-colors"
              >
                Needs Research
              </button>
            </div>
            <div className="flex space-x-3">
              <button
                onClick={handlePrevious}
                disabled={currentIndex === 0}
                className="px-4 py-2 bg-claude-tan hover:bg-claude-orange hover:text-white text-claude-brown rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
              >
                ← Previous
              </button>
              <button
                onClick={handleNext}
                disabled={currentIndex === questions.length - 1}
                className="px-4 py-2 bg-claude-orange hover:bg-claude-orange-dark text-white rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
              >
                Next →
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default ReviewInterface;
