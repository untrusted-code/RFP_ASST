import React, { useState } from 'react';

const QuestionCard = ({ question, index, onSelect, onUpdate }) => {
  const [copied, setCopied] = useState(false);

  const getStatusColor = () => {
    if (question.status === 'approved') return 'border-green-500 bg-green-50';
    if (question.status === 'needs_research') return 'border-yellow-500 bg-yellow-50';
    return 'border-claude-tan bg-white';
  };

  const getStatusIcon = () => {
    if (question.status === 'approved') return '✓';
    if (question.status === 'needs_research') return '⚠️';
    return '○';
  };

  const getConfidenceDots = (confidence) => {
    if (!confidence) return '○○○○○';
    const filled = Math.round(confidence / 20); // 0-5 dots
    return '●'.repeat(filled) + '○'.repeat(5 - filled);
  };

  const getConfidenceColor = (confidence) => {
    if (!confidence) return 'text-gray-400';
    if (confidence >= 90) return 'text-green-600';
    if (confidence >= 70) return 'text-yellow-600';
    return 'text-red-600';
  };

  const handleCopy = async (e) => {
    e.stopPropagation();
    if (question.answer) {
      await navigator.clipboard.writeText(question.answer);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  const handleStatusUpdate = async (e, newStatus) => {
    e.stopPropagation();
    await onUpdate({ status: newStatus });
  };

  return (
    <div
      onClick={() => onSelect(index)}
      className={`border-2 rounded-lg p-4 cursor-pointer transition-all hover:shadow-lg group ${getStatusColor()}`}
    >
      {/* Header */}
      <div className="flex items-start justify-between mb-3">
        <div className="flex-1">
          <div className="flex items-center space-x-2 mb-2">
            <span className="text-lg">{getStatusIcon()}</span>
            <span className="text-xs font-semibold text-claude-brown opacity-50">
              #{index + 1}
            </span>
            <h3 className="text-base font-semibold text-claude-brown line-clamp-2">
              {question.text}
            </h3>
          </div>
        </div>
      </div>

      {/* Answer Preview */}
      <div className="mb-3">
        {question.answer ? (
          <p className="text-sm text-claude-brown opacity-80 line-clamp-2">
            {question.answer}
          </p>
        ) : (
          <p className="text-sm text-gray-400 italic">No answer yet</p>
        )}
      </div>

      {/* Metadata */}
      <div className="text-xs text-claude-brown opacity-60 space-y-1 mb-3">
        {question.location?.section && (
          <div>Section: {question.location.section}</div>
        )}
        {question.qa_library_id && (
          <div>From: Q&A Library #{question.qa_library_id}</div>
        )}
        {question.confidence !== null && question.confidence !== undefined && (
          <div className="flex items-center space-x-2">
            <span>Confidence: {question.confidence}%</span>
            <span className={getConfidenceColor(question.confidence)}>
              {getConfidenceDots(question.confidence)}
            </span>
          </div>
        )}
      </div>

      {/* Actions */}
      <div className="flex items-center space-x-2 opacity-0 group-hover:opacity-100 transition-opacity">
        {/* Copy Button */}
        {question.answer && (
          <button
            onClick={handleCopy}
            className="px-3 py-1 text-xs bg-claude-tan hover:bg-claude-orange hover:text-white rounded transition-colors"
            title="Copy answer to clipboard"
          >
            {copied ? '✓ Copied!' : 'Copy'}
          </button>
        )}

        {/* Status Buttons */}
        {question.status !== 'approved' && (
          <button
            onClick={(e) => handleStatusUpdate(e, 'approved')}
            className="px-3 py-1 text-xs bg-green-500 hover:bg-green-600 text-white rounded transition-colors"
          >
            Approve
          </button>
        )}
        {question.status !== 'needs_research' && (
          <button
            onClick={(e) => handleStatusUpdate(e, 'needs_research')}
            className="px-3 py-1 text-xs bg-yellow-500 hover:bg-yellow-600 text-white rounded transition-colors"
          >
            Research
          </button>
        )}

        {/* Edit/View Button */}
        <button
          onClick={(e) => {
            e.stopPropagation();
            onSelect(index);
          }}
          className="px-3 py-1 text-xs bg-claude-orange hover:bg-claude-orange-dark text-white rounded transition-colors ml-auto"
        >
          {question.answer ? 'Edit' : 'Add Answer'}
        </button>
      </div>
    </div>
  );
};

export default QuestionCard;
