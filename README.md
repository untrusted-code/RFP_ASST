# RFP Assistant

An intelligent RFP (Request for Proposal) response assistant powered by LLMs (OpenAI GPT & Anthropic Claude). Upload RFP documents, automatically match questions with your company's Q&A library, and generate draft responses with confidence scoring.

## Features

- **Smart Question Extraction**: Automatically identifies questions in RFP documents
- **Intelligent Matching**: Matches RFP questions with your Q&A library using LLM-powered analysis
- **Multi-Provider Support**: Choose between OpenAI (GPT-3.5, GPT-4) or Anthropic (Claude)
- **Confidence Scoring**: Each answer includes a confidence score (High/Medium/Low)
- **Review Interface**: Intuitive UI for reviewing and editing AI-generated responses
- **Export Ready**: Export approved responses in various formats

## Tech Stack

- **Backend**: Python 3.11+, FastAPI, PostgreSQL
- **Frontend**: React + Vite, TailwindCSS
- **AI/LLM**: OpenAI API, Anthropic API
- **Database**: PostgreSQL 15+

---

## Quick Setup

### Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 15+ (or Docker)
- OpenAI API key and/or Anthropic API key

### 1. Clone the Repository

```bash
git clone https://github.com/untrusted-code/RFP_ASST.git
cd RFP_ASST
```

### 2. Set Up the Database

**Option A: Docker (Recommended)**

```bash
docker-compose up -d
```

**Option B: Native PostgreSQL**

See [03_DATABASE_SETUP_GUIDE.md](03_DATABASE_SETUP_GUIDE.md) for detailed instructions.

### 3. Configure Environment Variables

Copy the example environment file and add your API keys:

```bash
cp .env.example .env
```

Edit `.env` and add your actual API keys:

```env
# Required: Add your API keys
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...

# Database (default values work with Docker)
DATABASE_URL=postgresql://rfp_user:rfp_password_2024@localhost:5432/rfp_assistant
```

### 4. Set Up the Backend

```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment
# On Windows:
.venv\Scripts\activate
# On Mac/Linux:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run database migrations (if needed)
# The app will create tables automatically on first run

# Start the backend server
python main.py
```

Backend will run on: http://localhost:8000

### 5. Set Up the Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start the development server
npm run dev
```

Frontend will run on: http://localhost:5173

### 6. Access the Application

Open your browser and go to: **http://localhost:5173**

---

## Usage

### Upload an RFP

1. Click "Upload New RFP"
2. Select your RFP document (.txt, .docx, .pdf, .xlsx)
3. Choose your LLM provider (OpenAI or Anthropic)
4. Select the model ($ = cheapest, $$$ = most expensive)
5. Click "Upload & Process"

### Review & Edit Responses

1. The app will extract questions and match them with your Q&A library
2. Review each question-answer pair
3. Edit responses as needed
4. Approve or flag for further review

### Manage Your Q&A Library

Upload your company's Q&A library using the provided CSV template:

See [QA_LIBRARY_GUIDE.md](QA_LIBRARY_GUIDE.md) for details.

---

## Project Structure

```
RFP_ASST/
├── backend/              # Python backend (duplicated, use root files)
├── frontend/             # React frontend
│   ├── src/
│   │   ├── components/   # React components
│   │   ├── services/     # API services
│   │   └── styles/       # CSS styles
│   └── package.json
├── api/                  # API route handlers
├── models/               # Database models
├── services/             # Business logic
├── schemas/              # Pydantic schemas
├── utils/                # Utility functions
├── uploads/              # Temporary file uploads (gitignored)
├── exports/              # Generated exports (gitignored)
├── .env.example          # Environment template
├── main.py               # FastAPI app entry point
├── config.py             # Configuration
├── database.py           # Database connection
├── requirements.txt      # Python dependencies
└── docker-compose.yml    # Docker setup
```

---

## Configuration

### LLM Provider Settings

Edit `.env` to set defaults:

```env
# Default provider: openai or anthropic
DEFAULT_LLM_PROVIDER=openai

# Model selection
OPENAI_MODEL=gpt-3.5-turbo
ANTHROPIC_MODEL=claude-3-5-haiku-20241022
```

### Document Processing

Adjust these settings in `.env`:

```env
CHUNK_SIZE=15000
CHUNK_OVERLAP=500
QUESTION_BATCH_SIZE=3
HIGH_CONFIDENCE=90
MID_CONFIDENCE=70
```

---

## Additional Documentation

- **[03_DATABASE_SETUP_GUIDE.md](03_DATABASE_SETUP_GUIDE.md)** - Detailed database setup
- **[BACKEND_COMPLETE_STARTUP_GUIDE.md](BACKEND_COMPLETE_STARTUP_GUIDE.md)** - Backend deep dive
- **[QA_LIBRARY_GUIDE.md](QA_LIBRARY_GUIDE.md)** - How to create/manage your Q&A library
- **[REVIEW_INTERFACE_REDESIGN.md](REVIEW_INTERFACE_REDESIGN.md)** - UI design documentation

---

## Troubleshooting

### Database Connection Issues

```bash
# Check if PostgreSQL is running (Docker)
docker ps

# Restart database
docker-compose restart
```

### Port Already in Use

Backend (8000) or frontend (5173) port conflicts:

```bash
# Find and kill process using port
# Windows:
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Mac/Linux:
lsof -ti:8000 | xargs kill -9
```

### API Key Issues

- Verify your API keys are correct in `.env`
- Ensure `.env` is in the project root
- Check your API key has sufficient credits/quota

---

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Commit your changes: `git commit -m "Add feature"`
4. Push to the branch: `git push origin feature-name`
5. Submit a pull request

---

## License

MIT License - Feel free to use this for your projects!

---

## Support

Found a bug or have a feature request? Open an issue on GitHub!

---

**Built with Claude Code** 🤖
