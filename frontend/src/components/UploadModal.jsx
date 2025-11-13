import React, { useState } from 'react';
import { rfpAPI } from '../services/api';

const UploadModal = ({ onClose, onSuccess }) => {
  const [file, setFile] = useState(null);
  const [isDragging, setIsDragging] = useState(false);
  const [llmProvider, setLlmProvider] = useState('openai');
  const [llmModel, setLlmModel] = useState('gpt-3.5-turbo');
  const [uploading, setUploading] = useState(false);
  const [processing, setProcessing] = useState(false);
  const [error, setError] = useState(null);

  // Model options with cost indicators
  const modelOptions = {
    openai: [
      { value: 'gpt-3.5-turbo', label: 'GPT-3.5 Turbo', cost: '$' },
      { value: 'gpt-4o-mini', label: 'GPT-4o Mini', cost: '$' },
      { value: 'gpt-4o', label: 'GPT-4o', cost: '$$' },
      { value: 'gpt-4-turbo', label: 'GPT-4 Turbo', cost: '$$$' },
    ],
    anthropic: [
      { value: 'claude-3-5-haiku-20241022', label: 'Claude 3.5 Haiku', cost: '$' },
      { value: 'claude-sonnet-4-20250514', label: 'Claude Sonnet 4 (Best)', cost: '$$' },
    ],
  };

  const handleDragEnter = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(true);
  };

  const handleDragLeave = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);
  };

  const handleDragOver = (e) => {
    e.preventDefault();
    e.stopPropagation();
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);

    const files = e.dataTransfer.files;
    if (files && files.length > 0) {
      setFile(files[0]);
      setError(null);
    }
  };

  const handleFileSelect = (e) => {
    if (e.target.files && e.target.files.length > 0) {
      setFile(e.target.files[0]);
      setError(null);
    }
  };

  const handleProviderChange = (newProvider) => {
    setLlmProvider(newProvider);
    // Set default model for the provider
    if (newProvider === 'openai') {
      setLlmModel('gpt-3.5-turbo');
    } else {
      setLlmModel('claude-3-5-haiku-20241022');
    }
  };

  const handleUpload = async () => {
    if (!file) {
      setError('Please select a file to upload');
      return;
    }

    try {
      setUploading(true);
      setError(null);

      // Upload the file
      const uploadResult = await rfpAPI.upload(file);
      const rfpId = uploadResult.id;

      setUploading(false);
      setProcessing(true);

      // Start processing
      await rfpAPI.process(rfpId, llmProvider, llmModel);

      // Success
      onSuccess();
    } catch (err) {
      setError(err.response?.data?.detail || err.message || 'Upload failed');
      setUploading(false);
      setProcessing(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg shadow-xl max-w-md w-full mx-4">
        {/* Header */}
        <div className="px-6 py-4 border-b border-claude-tan flex items-center justify-between">
          <h3 className="text-xl font-semibold text-claude-brown">Upload RFP</h3>
          <button
            onClick={onClose}
            className="text-claude-brown hover:text-claude-orange transition-colors"
            disabled={uploading || processing}
          >
            <svg
              className="w-6 h-6"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M6 18L18 6M6 6l12 12"
              />
            </svg>
          </button>
        </div>

        {/* Body */}
        <div className="px-6 py-4">
          {/* File Upload Area */}
          <div
            className={`border-2 border-dashed rounded-lg p-8 text-center transition-colors ${
              isDragging
                ? 'border-claude-orange bg-claude-cream'
                : 'border-claude-tan hover:border-claude-orange'
            }`}
            onDragEnter={handleDragEnter}
            onDragOver={handleDragOver}
            onDragLeave={handleDragLeave}
            onDrop={handleDrop}
          >
            {file ? (
              <div className="space-y-2">
                <svg
                  className="mx-auto h-12 w-12 text-claude-orange"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
                  />
                </svg>
                <p className="text-sm font-medium text-claude-brown">{file.name}</p>
                <p className="text-xs text-claude-brown opacity-70">
                  {(file.size / 1024 / 1024).toFixed(2)} MB
                </p>
                <button
                  onClick={() => setFile(null)}
                  className="text-sm text-claude-orange hover:underline"
                  disabled={uploading || processing}
                >
                  Remove
                </button>
              </div>
            ) : (
              <div className="space-y-2">
                <svg
                  className="mx-auto h-12 w-12 text-claude-brown opacity-40"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"
                  />
                </svg>
                <p className="text-sm font-medium text-claude-brown">
                  Drag & drop file here
                </p>
                <p className="text-xs text-claude-brown opacity-70">or click to browse</p>
                <input
                  type="file"
                  accept=".docx,.pdf,.xlsx,.txt"
                  onChange={handleFileSelect}
                  className="hidden"
                  id="file-input"
                  disabled={uploading || processing}
                />
                <label
                  htmlFor="file-input"
                  className="inline-block px-4 py-2 bg-claude-tan text-claude-brown rounded-lg cursor-pointer hover:bg-claude-orange hover:text-white transition-colors text-sm font-medium"
                >
                  Choose File
                </label>
                <p className="text-xs text-claude-brown opacity-70 mt-2">
                  Supported: DOCX, PDF, XLSX, TXT
                </p>
              </div>
            )}
          </div>

          {/* LLM Settings */}
          <div className="mt-4 space-y-4">
            <div>
              <label className="block text-sm font-medium text-claude-brown mb-1">
                LLM Provider
              </label>
              <select
                value={llmProvider}
                onChange={(e) => handleProviderChange(e.target.value)}
                className="w-full px-3 py-2 border border-claude-tan rounded-lg focus:outline-none focus:ring-2 focus:ring-claude-orange"
                disabled={uploading || processing}
              >
                <option value="openai">OpenAI</option>
                <option value="anthropic">Anthropic (Claude)</option>
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-claude-brown mb-1">
                Model
              </label>
              <select
                value={llmModel}
                onChange={(e) => setLlmModel(e.target.value)}
                className="w-full px-3 py-2 border border-claude-tan rounded-lg focus:outline-none focus:ring-2 focus:ring-claude-orange"
                disabled={uploading || processing}
              >
                {modelOptions[llmProvider].map((model) => (
                  <option key={model.value} value={model.value}>
                    {model.label} {model.cost}
                  </option>
                ))}
              </select>
              <p className="text-xs text-claude-brown opacity-60 mt-1">
                $ = Cheapest, $$ = Moderate, $$$ = Expensive
              </p>
            </div>
          </div>

          {/* Error Message */}
          {error && (
            <div className="mt-4 p-3 bg-red-50 border border-red-200 rounded-lg">
              <p className="text-sm text-red-800">{error}</p>
            </div>
          )}

          {/* Processing Status */}
          {(uploading || processing) && (
            <div className="mt-4 p-3 bg-claude-cream border border-claude-tan rounded-lg">
              <div className="flex items-center space-x-3">
                <div className="animate-spin rounded-full h-5 w-5 border-2 border-claude-orange border-t-transparent"></div>
                <p className="text-sm text-claude-brown">
                  {uploading && 'Uploading file...'}
                  {processing && 'Processing RFP (extracting questions and matching answers)...'}
                </p>
              </div>
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="px-6 py-4 border-t border-claude-tan flex justify-end space-x-3">
          <button
            onClick={onClose}
            className="px-4 py-2 text-claude-brown hover:bg-claude-tan rounded-lg transition-colors"
            disabled={uploading || processing}
          >
            Cancel
          </button>
          <button
            onClick={handleUpload}
            className="px-4 py-2 bg-claude-orange hover:bg-claude-orange-dark text-white rounded-lg transition-colors font-medium disabled:opacity-50 disabled:cursor-not-allowed"
            disabled={!file || uploading || processing}
          >
            Upload & Process
          </button>
        </div>
      </div>
    </div>
  );
};

export default UploadModal;
