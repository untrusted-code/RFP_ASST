# RFP Assistant V1 - Frontend

React-based frontend for the RFP Assistant application with Claude-inspired design.

## Features

- 🎨 Claude-inspired warm color palette
- 📊 Dashboard with RFP overview and stats
- 📤 Drag-and-drop file upload
- ✏️ Question-by-question review interface
- 📚 Q&A Library management
- 🔄 Real-time progress tracking
- 🎯 Confidence scoring with color coding

## Tech Stack

- **React 18** - UI framework
- **Vite** - Fast build tool
- **Tailwind CSS** - Styling with custom Claude colors
- **React Router** - Client-side routing
- **React Query** - Data fetching and caching
- **Axios** - HTTP client

## Getting Started

### Prerequisites

- Node.js 18+ and npm
- Backend API running on http://localhost:8000

### Installation

1. Install dependencies:
```bash
cd frontend
npm install
```

2. Start development server:
```bash
npm run dev
```

3. Open browser to http://localhost:5173

### Build for Production

```bash
npm run build
```

The built files will be in the `dist/` directory.

## Project Structure

```
frontend/
├── src/
│   ├── components/
│   │   ├── Header.jsx          # App header with navigation
│   │   ├── Dashboard.jsx       # Main dashboard view
│   │   ├── UploadModal.jsx     # RFP upload modal
│   │   ├── ReviewInterface.jsx # Question review/edit interface
│   │   ├── QALibrary.jsx       # Q&A library management
│   │   └── Settings.jsx        # Settings page
│   ├── services/
│   │   └── api.js              # API client for backend
│   ├── App.jsx                 # Main app with routing
│   ├── main.jsx                # Entry point
│   └── index.css               # Global styles + Tailwind
├── tailwind.config.js          # Tailwind with Claude colors
├── vite.config.js              # Vite configuration
└── package.json
```

## Color Palette (Claude-Inspired)

- **claude-cream**: #F4EFE6 (Background)
- **claude-cream-light**: #FAF7F2 (Lighter background)
- **claude-tan**: #E8DCC8 (Borders, secondary elements)
- **claude-brown**: #2C2416 (Primary text)
- **claude-charcoal**: #1F1F1F (Dark text)
- **claude-orange**: #D97706 (Primary accent, buttons)
- **claude-orange-light**: #F59E0B (Hover states)
- **claude-orange-dark**: #B45309 (Active states)

## API Integration

The frontend connects to the backend API at `http://localhost:8000`. API calls are defined in `src/services/api.js`:

- **RFP Management**: Upload, process, review, export
- **Q&A Library**: List, upload CSV, search, filter
- **Health Check**: Backend status

## Development Tips

- Hot module replacement (HMR) is enabled
- API proxy configured in `vite.config.js`
- Tailwind classes auto-complete in VSCode with Tailwind extension
- React DevTools recommended for debugging

## Troubleshooting

### Backend Connection Issues
- Ensure backend is running on http://localhost:8000
- Check CORS settings in backend `.env` file
- Verify `CORS_ORIGINS` includes `http://localhost:5173`

### Build Errors
- Clear node_modules and reinstall: `rm -rf node_modules && npm install`
- Clear Vite cache: `rm -rf node_modules/.vite`

### Styling Issues
- Rebuild Tailwind: Delete `dist/` and rebuild
- Check browser console for CSS errors

## Future Enhancements

- [ ] Dark mode toggle
- [ ] Advanced search and filtering
- [ ] Bulk question operations
- [ ] Export preview
- [ ] User authentication
- [ ] Real-time collaboration
- [ ] Analytics dashboard

## License

Proprietary - Precision Analytics Group, LLC
