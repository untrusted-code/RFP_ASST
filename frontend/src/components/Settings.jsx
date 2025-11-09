import React from 'react';

const Settings = () => {
  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <h2 className="text-3xl font-serif font-bold text-claude-brown mb-8">Settings</h2>

      <div className="bg-white rounded-lg shadow-md border border-claude-tan p-6">
        <div className="space-y-6">
          {/* LLM Configuration */}
          <div>
            <h3 className="text-xl font-semibold text-claude-brown mb-4">
              LLM Configuration
            </h3>
            <p className="text-sm text-claude-brown opacity-70 mb-4">
              LLM settings are configured in the backend <code>.env</code> file.
            </p>
            <div className="bg-claude-cream rounded-lg p-4">
              <p className="text-sm font-mono text-claude-brown">
                OPENAI_API_KEY=your-key-here
                <br />
                ANTHROPIC_API_KEY=your-key-here
                <br />
                DEFAULT_LLM_PROVIDER=openai
              </p>
            </div>
          </div>

          {/* Processing Options */}
          <div>
            <h3 className="text-xl font-semibold text-claude-brown mb-4">
              Processing Options
            </h3>
            <p className="text-sm text-claude-brown opacity-70">
              Processing settings like chunk size and confidence thresholds are configured in the backend.
            </p>
          </div>

          {/* About */}
          <div>
            <h3 className="text-xl font-semibold text-claude-brown mb-4">About</h3>
            <p className="text-sm text-claude-brown opacity-70">
              <strong>RFP Assistant V1</strong> - Powered by AI
              <br />
              Built with React, FastAPI, and Claude
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Settings;
