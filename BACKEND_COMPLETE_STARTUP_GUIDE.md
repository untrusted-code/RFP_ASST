# RFP Assistant Backend - Complete Startup Guide

**Status:** ✅ 100% Complete  
**Date:** November 9, 2025

---

## 🎉 Backend Generation Complete!

All 23 backend files have been generated and are ready to use.

---

## 📦 What You Have

### Complete Backend Application
- **23 Python files** - Full FastAPI backend
- **3 Database files** - Schema, seed data, Docker Compose
- **Configuration** - Environment variables and settings
- **API Documentation** - Auto-generated OpenAPI/Swagger docs
- **LLM Integration** - OpenAI and Anthropic providers
- **Document Processing** - DOCX, PDF, XLSX, TXT support

---

## 🚀 Quick Start (5 Minutes)

### Step 1: Database Setup (2 min)

```bash
# Start PostgreSQL with Docker
cd /path/to/rfp-assistant
docker-compose up -d

# Wait for database to be ready (about 10 seconds)
docker-compose logs -f postgres

# Create schema and load seed data
docker exec -i rfp-assistant-db psql -U rfp_user -d rfp_assistant < 01_database_schema.sql
docker exec -i rfp-assistant-db psql -U rfp_user -d rfp_assistant < 02_seed_data.sql
```

### Step 2: Python Environment Setup (2 min)

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate it
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Configuration (1 min)

```bash
# Copy environment template
cp .env.example .env

# Edit .env file - ADD YOUR API KEYS:
nano .env  # or use your preferred editor

# Required changes in .env:
# OPENAI_API_KEY=sk-...          # Your OpenAI API key
# ANTHROPIC_API_KEY=sk-ant-...   # Your Anthropic API key
```

### Step 4: Run the Backend (30 seconds)

```bash
# Start the FastAPI server
uvicorn main:app --reload --port 8000

# Server will start at: http://localhost:8000
# API docs available at: http://localhost:8000/docs
```

---

## ✅ Verification Steps

### 1. Check Health Endpoint

```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "database": "connected",
  "api": "running"
}
```

### 2. Check Q&A Library

```bash
curl http://localhost:8000/api/qa-library/
```

Should return 20 Q&A entries from seed data.

### 3. Browse API Documentation

Open in your browser:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

---

## 📝 Testing the API

### Test 1: Upload an RFP

```bash
# Create a test RFP file (or use any .txt, .docx, .pdf, .xlsx file)
echo "Q1. What is your annual revenue?
Q2. How many employees do you have?
Q3. What are your security certifications?" > test_rfp.txt

# Upload it
curl -X POST "http://localhost:8000/api/rfp/upload" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@test_rfp.txt"
```

Response will include `rfp_id` - note this for next steps.

### Test 2: Process the RFP

```bash
# Replace {rfp_id} with the ID from upload response
curl -X POST "http://localhost:8000/api/rfp/{rfp_id}/process" \
  -H "Content-Type: application/json" \
  -d '{
    "llm_provider": "openai",
    "llm_model": "gpt-3.5-turbo"
  }'
```

Processing happens in background. Takes 1-3 minutes.

### Test 3: Check Processing Status

```bash
# Check RFP status
curl "http://localhost:8000/api/rfp/{rfp_id}"
```

Wait until `status` changes from `"processing"` to `"review"`.

### Test 4: View Extracted Questions

```bash
# Get all questions with answers
curl "http://localhost:8000/api/rfp/{rfp_id}/questions"
```

You'll see questions matched to Q&A library with confidence scores!

---

## 🏗️ Project Structure

```
rfp-assistant/
│
├── database/
│   ├── 01_database_schema.sql          # Database schema
│   ├── 02_seed_data.sql                # Sample data (20 Q&As, 5 stakeholders)
│   ├── 03_DATABASE_SETUP_GUIDE.md      # Database setup instructions
│   ├── 04_qa_library_template.csv      # CSV template
│   └── 05_docker-compose.yml           # Docker configuration
│
└── backend/
    ├── main.py                          # FastAPI entry point ⭐
    ├── config.py                        # Settings management
    ├── database.py                      # Database connection
    ├── requirements.txt                 # Python dependencies
    ├── .env.example                     # Environment template
    │
    ├── models/                          # SQLAlchemy models
    │   ├── __init__.py
    │   ├── rfp.py                      # RFP Document model
    │   ├── qa_library.py               # Q&A Library model
    │   └── stakeholder.py              # Stakeholder model
    │
    ├── schemas/                         # Pydantic schemas
    │   ├── __init__.py
    │   ├── common.py                   # Common schemas
    │   ├── rfp.py                      # RFP schemas
    │   └── qa.py                       # Q&A schemas
    │
    ├── services/                        # Business logic
    │   ├── __init__.py
    │   ├── llm_provider.py             # LLM abstraction ⭐
    │   ├── document_processor.py       # Document parsing ⭐
    │   ├── question_extractor.py       # Question extraction ⭐
    │   └── question_matcher.py         # Question matching ⭐
    │
    ├── api/                             # API routes
    │   ├── __init__.py
    │   ├── rfp.py                      # RFP endpoints ⭐
    │   └── qa_library.py               # Q&A endpoints
    │
    └── utils/                           # Utilities
        ├── __init__.py
        └── file_handler.py             # File upload/storage
```

---

## 🔧 Configuration Options

### Environment Variables (.env)

```bash
# Database
DATABASE_URL=postgresql://rfp_user:rfp_password_2024@localhost:5432/rfp_assistant

# LLM API Keys
OPENAI_API_KEY=sk-...              # Get from platform.openai.com
ANTHROPIC_API_KEY=sk-ant-...       # Get from console.anthropic.com

# Default Models
DEFAULT_LLM_PROVIDER=openai
OPENAI_MODEL=gpt-3.5-turbo
ANTHROPIC_MODEL=claude-haiku-3-5-20241022

# Processing Configuration
CHUNK_SIZE=15000                    # Characters per chunk
CHUNK_OVERLAP=500                   # Overlap between chunks
QUESTION_BATCH_SIZE=3               # Questions per LLM call

# Confidence Thresholds
HIGH_CONFIDENCE=90                  # 90%+ = auto-populate
MID_CONFIDENCE=70                   # 70-89% = flag for review
LOW_CONFIDENCE=70                   # <70% = needs research

# File Storage
UPLOAD_DIR=./uploads
EXPORT_DIR=./exports
MAX_FILE_SIZE=52428800              # 50 MB

# Server
HOST=0.0.0.0
PORT=8000
ENVIRONMENT=development
CORS_ORIGINS=http://localhost:5173,http://localhost:3000

# Logging
LOG_LEVEL=INFO
```

---

## 📋 API Endpoints Overview

### RFP Management
- `POST /api/rfp/upload` - Upload RFP document
- `POST /api/rfp/{id}/process` - Start processing
- `GET /api/rfp/{id}` - Get RFP details with questions
- `GET /api/rfp/{id}/questions` - Get all questions
- `PUT /api/rfp/{id}/questions/{qid}` - Update question/answer
- `POST /api/rfp/{id}/export` - Export completed RFP
- `GET /api/rfp/` - List all RFPs
- `DELETE /api/rfp/{id}` - Delete RFP

### Q&A Library Management
- `GET /api/qa-library/` - List all Q&A entries
- `GET /api/qa-library/{id}` - Get specific Q&A entry
- `POST /api/qa-library/upload` - Upload CSV to replace library
- `DELETE /api/qa-library/{id}` - Delete Q&A entry
- `DELETE /api/qa-library/` - Clear entire library
- `GET /api/qa-library/stats/summary` - Get statistics

### System
- `GET /` - API information
- `GET /health` - Health check
- `GET /docs` - Swagger UI documentation
- `GET /redoc` - ReDoc documentation

---

## 🐛 Troubleshooting

### Database Connection Failed

```bash
# Check if PostgreSQL is running
docker ps

# Check database logs
docker-compose logs postgres

# Restart database
docker-compose restart postgres
```

### Import Errors in Python

```bash
# Make sure virtual environment is activated
which python  # Should show path to venv

# Reinstall dependencies
pip install --upgrade -r requirements.txt
```

### LLM API Errors

```bash
# Verify API keys are set
echo $OPENAI_API_KEY     # Should not be empty
echo $ANTHROPIC_API_KEY  # Should not be empty

# Check .env file
cat .env | grep API_KEY
```

### Port Already in Use

```bash
# Kill process on port 8000
# On Mac/Linux:
lsof -ti:8000 | xargs kill -9

# On Windows:
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Or use different port:
uvicorn main:app --reload --port 8001
```

---

## 📊 Monitoring & Logs

### View Application Logs

```bash
# Run with more verbose logging
LOG_LEVEL=DEBUG uvicorn main:app --reload

# Or check log output in terminal where server is running
```

### Database Logs

```bash
# View PostgreSQL logs
docker-compose logs -f postgres

# Connect to database to inspect data
docker exec -it rfp-assistant-db psql -U rfp_user -d rfp_assistant

# Check tables
\dt

# View Q&A library
SELECT id, LEFT(question, 50) as question FROM qa_library LIMIT 5;
```

---

## 🚦 Next Steps

### Phase 0 Complete ✅
- ✅ Backend API fully functional
- ✅ Database schema and seed data
- ✅ LLM integration (OpenAI + Anthropic)
- ✅ Document processing (4 formats)
- ✅ Question extraction and matching
- ✅ Review workflow API

### Ready for Phase 1:
1. **Frontend Development** - React application
2. **Export Functionality** - Generate completed RFPs
3. **User Response History** - Learn from edits
4. **AI-Generated Answers** - RAG when no Q&A match
5. **Analytics Dashboard** - Track usage and gaps
6. **Enhanced Testing** - Integration and E2E tests

---

## 💡 Tips for Development

### Hot Reload
```bash
# FastAPI auto-reloads on code changes with --reload flag
uvicorn main:app --reload --port 8000
```

### API Testing
```bash
# Use httpie for easier API testing
pip install httpie

# Example:
http POST localhost:8000/api/rfp/upload file@test_rfp.txt
```

### Database Migrations
```bash
# For future schema changes, use Alembic
pip install alembic
alembic init migrations
```

---

## 📞 Support & Resources

### Documentation
- FastAPI Docs: https://fastapi.tiangolo.com
- PostgreSQL Docs: https://www.postgresql.org/docs
- OpenAI API: https://platform.openai.com/docs
- Anthropic API: https://docs.anthropic.com

### Project Documentation
- Architecture Decisions: `RFP_Architecture_Decisions.md`
- User Flow: `RFP_Assistant_User_Flow.md`
- Development Plan: `RFP_Assistant_Development_Plan.md`
- Quick Reference: `RFP_Quick_Reference.md`

---

## ✅ Success Checklist

- [ ] PostgreSQL running via Docker
- [ ] Database schema created
- [ ] Seed data loaded (20 Q&As, 5 stakeholders)
- [ ] Python virtual environment activated
- [ ] Dependencies installed
- [ ] .env file configured with API keys
- [ ] Backend server running on port 8000
- [ ] Health check returns "healthy"
- [ ] API documentation accessible
- [ ] Successfully uploaded and processed a test RFP

---

**Congratulations!** 🎉

Your RFP Assistant backend is fully operational and ready for frontend integration!

**Next:** Generate the React frontend to complete Phase 0.
