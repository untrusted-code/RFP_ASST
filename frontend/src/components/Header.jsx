import React from 'react';
import { Link, useLocation } from 'react-router-dom';

const Header = () => {
  const location = useLocation();

  const isActive = (path) => location.pathname === path;

  return (
    <header className="bg-claude-cream border-b-2 border-claude-tan shadow-sm">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center py-4">
          {/* Logo and Title */}
          <Link to="/" className="flex flex-col">
            <h1 className="text-3xl font-serif font-bold text-claude-brown">
              RFP Assistant V1
            </h1>
            <p className="text-sm text-claude-orange font-medium italic">
              powered by AI
            </p>
          </Link>

          {/* Navigation */}
          <nav className="flex items-center space-x-6">
            <Link
              to="/"
              className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                isActive('/')
                  ? 'bg-claude-orange text-white'
                  : 'text-claude-brown hover:bg-claude-tan'
              }`}
            >
              Dashboard
            </Link>
            <Link
              to="/qa-library"
              className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                isActive('/qa-library')
                  ? 'bg-claude-orange text-white'
                  : 'text-claude-brown hover:bg-claude-tan'
              }`}
            >
              Q&A Library
            </Link>
            <Link
              to="/settings"
              className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                isActive('/settings')
                  ? 'bg-claude-orange text-white'
                  : 'text-claude-brown hover:bg-claude-tan'
              }`}
            >
              ⚙️ Settings
            </Link>
          </nav>
        </div>
      </div>
    </header>
  );
};

export default Header;
