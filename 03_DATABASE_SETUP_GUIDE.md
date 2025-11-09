# Database Setup Guide - RFP Assistant

**Date:** November 9, 2025  
**Database:** PostgreSQL 15+

---

## Quick Start (Choose One Method)

### Option A: Docker (Recommended - Faster Setup)
### Option B: Native PostgreSQL Installation

---

## Option A: Docker Setup (Recommended)

### Prerequisites
- Docker Desktop installed and running
- Terminal/Command Prompt access

### Step 1: Create Docker Compose File

Create a file named `docker-compose.yml` in your project root:

```yaml
version: '3.8'

services:
  postgres:
    image: postgres:15
    container_name: rfp-assistant-db
    environment:
      POSTGRES_USER: rfp_user
      POSTGRES_PASSWORD: rfp_password_2024
      POSTGRES_DB: rfp_assistant
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./database/init:/docker-entrypoint-initdb.d
    restart: unless-stopped
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U rfp_user"]
      interval: 10s
      timeout: 5s
      retries: 5

volumes:
  postgres_data:
    driver: local
```

### Step 2: Start PostgreSQL

```bash
# Start the database
docker-compose up -d

# Verify it's running
docker ps

# Check logs
docker-compose logs postgres
```

### Step 3: Run Schema and Seed Scripts

```bash
# Connect to the database
docker exec -i rfp-assistant-db psql -U rfp_user -d rfp_assistant < 01_database_schema.sql

# Load seed data
docker exec -i rfp-assistant-db psql -U rfp_user -d rfp_assistant < 02_seed_data.sql
```

### Step 4: Verify Database Setup

```bash
# Connect to PostgreSQL
docker exec -it rfp-assistant-db psql -U rfp_user -d rfp_assistant

# Inside psql, run:
\dt                                    # List all tables
SELECT COUNT(*) FROM qa_library;       # Should return 20
SELECT COUNT(*) FROM stakeholders;     # Should return 5
\q                                     # Quit psql
```

### Docker Management Commands

```bash
# Stop the database
docker-compose down

# Stop and remove all data (WARNING: Deletes all data!)
docker-compose down -v

# Restart the database
docker-compose restart

# View logs
docker-compose logs -f postgres

# Access PostgreSQL shell
docker exec -it rfp-assistant-db psql -U rfp_user -d rfp_assistant

# Backup database
docker exec rfp-assistant-db pg_dump -U rfp_user rfp_assistant > backup.sql

# Restore database
docker exec -i rfp-assistant-db psql -U rfp_user -d rfp_assistant < backup.sql
```

---

## Option B: Native PostgreSQL Installation

### Step 1: Install PostgreSQL

**Windows:**
1. Download PostgreSQL 15+ from https://www.postgresql.org/download/windows/
2. Run the installer
3. Remember the password you set for the `postgres` user
4. Default port is 5432

**macOS:**
```bash
# Using Homebrew
brew install postgresql@15
brew services start postgresql@15
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install postgresql-15 postgresql-contrib
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

### Step 2: Create Database and User

```bash
# Connect as postgres superuser
sudo -u postgres psql

# Or on Windows (in Command Prompt as Administrator):
psql -U postgres
```

Inside psql, run:

```sql
-- Create user
CREATE USER rfp_user WITH PASSWORD 'rfp_password_2024';

-- Create database
CREATE DATABASE rfp_assistant OWNER rfp_user;

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE rfp_assistant TO rfp_user;

-- Connect to the new database
\c rfp_assistant

-- Grant schema privileges
GRANT ALL ON SCHEMA public TO rfp_user;

-- Exit
\q
```

### Step 3: Run Schema and Seed Scripts

```bash
# Run schema creation
psql -U rfp_user -d rfp_assistant -f 01_database_schema.sql

# Run seed data
psql -U rfp_user -d rfp_assistant -f 02_seed_data.sql
```

### Step 4: Verify Database Setup

```bash
# Connect to database
psql -U rfp_user -d rfp_assistant

# Inside psql:
\dt                                    # List tables
SELECT COUNT(*) FROM qa_library;       # Should return 20
SELECT COUNT(*) FROM stakeholders;     # Should return 5
\q
```

### Native PostgreSQL Management

```bash
# Start PostgreSQL (macOS with Homebrew)
brew services start postgresql@15

# Start PostgreSQL (Linux)
sudo systemctl start postgresql

# Stop PostgreSQL (macOS)
brew services stop postgresql@15

# Stop PostgreSQL (Linux)
sudo systemctl stop postgresql

# Backup database
pg_dump -U rfp_user rfp_assistant > backup.sql

# Restore database
psql -U rfp_user -d rfp_assistant < backup.sql
```

---

## Environment Configuration

### Create .env File

Create a `.env` file in your backend directory:

```bash
# Database Configuration
DATABASE_URL=postgresql://rfp_user:rfp_password_2024@localhost:5432/rfp_assistant

# For SQLAlchemy (alternative format)
DB_USER=rfp_user
DB_PASSWORD=rfp_password_2024
DB_HOST=localhost
DB_PORT=5432
DB_NAME=rfp_assistant

# LLM API Keys (add your actual keys)
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...

# Default Models
DEFAULT_LLM_PROVIDER=openai
OPENAI_MODEL=gpt-3.5-turbo
ANTHROPIC_MODEL=claude-haiku-3-5-20241022

# File Storage
UPLOAD_DIR=./uploads
EXPORT_DIR=./exports

# Configuration
CHUNK_SIZE=15000
CHUNK_OVERLAP=500
QUESTION_BATCH_SIZE=3
MAX_FILE_SIZE=52428800

# Server
PORT=8000
HOST=0.0.0.0
```

---

## Database Connection Test

### Python Test Script

Create a file `test_db_connection.py`:

```python
import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

print(f"Testing connection to: {DATABASE_URL}")

try:
    engine = create_engine(DATABASE_URL)
    with engine.connect() as conn:
        result = conn.execute(text("SELECT version();"))
        version = result.fetchone()[0]
        print(f"✅ Database connected successfully!")
        print(f"PostgreSQL version: {version}")
        
        # Test tables exist
        result = conn.execute(text("""
            SELECT tablename FROM pg_tables 
            WHERE schemaname = 'public' 
            ORDER BY tablename;
        """))
        tables = [row[0] for row in result]
        print(f"\n✅ Tables found: {tables}")
        
        # Count records
        result = conn.execute(text("SELECT COUNT(*) FROM qa_library;"))
        qa_count = result.fetchone()[0]
        print(f"✅ Q&A Library records: {qa_count}")
        
        result = conn.execute(text("SELECT COUNT(*) FROM stakeholders;"))
        stakeholder_count = result.fetchone()[0]
        print(f"✅ Stakeholder records: {stakeholder_count}")
        
except Exception as e:
    print(f"❌ Connection failed: {e}")
```

Run it:

```bash
python test_db_connection.py
```

Expected output:
```
Testing connection to: postgresql://rfp_user:***@localhost:5432/rfp_assistant
✅ Database connected successfully!
PostgreSQL version: PostgreSQL 15.x ...
✅ Tables found: ['qa_library', 'rfp_documents', 'stakeholders']
✅ Q&A Library records: 20
✅ Stakeholder records: 5
```

---

## Troubleshooting

### Connection Refused

**Docker:**
```bash
# Check if container is running
docker ps

# Check container logs
docker-compose logs postgres

# Restart container
docker-compose restart
```

**Native:**
```bash
# Check if PostgreSQL is running
# macOS:
brew services list | grep postgresql

# Linux:
sudo systemctl status postgresql

# Start if not running
sudo systemctl start postgresql
```

### Authentication Failed

1. Check username/password in `.env` file
2. Verify they match what you set during setup
3. For Docker, check `docker-compose.yml` environment variables

### Port Already in Use

If port 5432 is already in use:

**Docker:** Edit `docker-compose.yml`:
```yaml
ports:
  - "5433:5432"  # Use local port 5433 instead
```

Then update `.env`:
```bash
DATABASE_URL=postgresql://rfp_user:rfp_password_2024@localhost:5433/rfp_assistant
```

### Permission Denied

**Native PostgreSQL:**
```sql
-- Connect as postgres superuser
sudo -u postgres psql

-- Grant all privileges
GRANT ALL PRIVILEGES ON DATABASE rfp_assistant TO rfp_user;
\c rfp_assistant
GRANT ALL ON SCHEMA public TO rfp_user;
GRANT ALL ON ALL TABLES IN SCHEMA public TO rfp_user;
```

---

## Schema Changes During Development

If you need to rebuild the schema (WARNING: Deletes all data!):

```bash
# Drop all tables
psql -U rfp_user -d rfp_assistant -c "DROP TABLE IF EXISTS rfp_documents, qa_library, stakeholders CASCADE;"

# Recreate schema
psql -U rfp_user -d rfp_assistant -f 01_database_schema.sql

# Reload seed data
psql -U rfp_user -d rfp_assistant -f 02_seed_data.sql
```

---

## Database Management Tools (Optional)

### pgAdmin (GUI Tool)
- Download: https://www.pgadmin.org/download/
- Provides visual interface for database management
- Useful for debugging and data exploration

### DBeaver (GUI Tool)
- Download: https://dbeaver.io/download/
- Free, cross-platform database tool
- Supports multiple database types

### Connection Details for GUI Tools:
- **Host:** localhost
- **Port:** 5432 (or 5433 if using Docker alternate port)
- **Database:** rfp_assistant
- **Username:** rfp_user
- **Password:** rfp_password_2024

---

## Next Steps

Once database is set up and verified:

1. ✅ Database running and accessible
2. ✅ Schema created (3 tables)
3. ✅ Seed data loaded (20 Q&A pairs, 5 stakeholders)
4. ✅ `.env` file configured
5. ✅ Connection test passed

**Ready to proceed with backend development!**

---

## Production Considerations (Future)

### Security
- Change default password
- Use environment-specific passwords
- Restrict network access
- Enable SSL/TLS

### Backups
- Automated daily backups
- Off-site backup storage
- Test restore procedures
- Point-in-time recovery

### Monitoring
- Database performance metrics
- Query performance analysis
- Connection pool monitoring
- Disk space alerts

### Migration to Azure
- Azure Database for PostgreSQL
- Automated backups included
- High availability options
- Easy scaling

---

**Setup Complete!** 🎉

Your PostgreSQL database is ready for the RFP Assistant application.
