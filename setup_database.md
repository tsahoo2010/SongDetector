# 🗄️ PostgreSQL Database Setup Guide

## Option 1: Local PostgreSQL

### 1. Install PostgreSQL
- **Windows**: Download from https://www.postgresql.org/download/windows/
- **Mac**: `brew install postgresql`
- **Linux**: `sudo apt-get install postgresql postgresql-contrib`

### 2. Create Database
```bash
# Connect to PostgreSQL
psql -U postgres

# Create database
CREATE DATABASE songdetector;

# Create user (optional but recommended)
CREATE USER songuser WITH PASSWORD 'yourpassword';
GRANT ALL PRIVILEGES ON DATABASE songdetector TO songuser;

# Exit
\q
```

### 3. Configure Environment
Copy `.env.example` to `.env`:
```bash
DATABASE_URL=postgresql://username:password@localhost:5432/songdetector
```

### 4. Install Dependencies and Run
```bash
pip install -r requirements.txt
python app.py
```

---

## Option 2: Supabase (Cloud PostgreSQL)

### 1. Create Supabase Account
Go to https://supabase.com and create a free account

### 2. Create Project
- Click "New Project"
- Choose organization
- Set project name and database password
- Choose region
- Click "Create new project"

### 3. Get Database URL
- Go to Project Settings → Database
- Find "Connection string" section
- Copy the URI connection string

### 4. Configure Environment
Create `.env` file:
```bash
DATABASE_URL=postgresql://postgres:[YOUR-PASSWORD]@db.[PROJECT-REF].supabase.co:5432/postgres
```

### 5. Update Connection Pooling (Recommended)
For Supabase, use the connection pooler:
```bash
DATABASE_URL=postgresql://postgres.[PROJECT-REF]:[YOUR-PASSWORD]@aws-0-us-west-1.pooler.supabase.com:6543/postgres
```

### 6. Install and Run
```bash
pip install -r requirements.txt
python app.py
```

---

## Option 3: Other Cloud Providers

### Neon (Serverless PostgreSQL)
1. Sign up at https://neon.tech
2. Create project
3. Copy connection string
4. Add to `.env`

### Railway
1. Sign up at https://railway.app
2. Create PostgreSQL database
3. Copy connection string
4. Add to `.env`

### ElephantSQL (Free tier available)
1. Sign up at https://www.elephantsql.com
2. Create instance
3. Copy connection string
4. Add to `.env`

---

## Database Schema

The app automatically creates this table:

```sql
CREATE TABLE song_fingerprints (
    id SERIAL PRIMARY KEY,
    fingerprint VARCHAR(32) UNIQUE NOT NULL,
    song_name VARCHAR(255) NOT NULL,
    file_path VARCHAR(500) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_fingerprint ON song_fingerprints(fingerprint);
```

## Troubleshooting

### Connection Error
- Check if PostgreSQL is running: `pg_isready`
- Verify credentials in `.env`
- Check firewall settings

### SSL Error with Supabase
Add `?sslmode=require` to connection string:
```
DATABASE_URL=postgresql://...?sslmode=require
```

### Create Connection Pool Issues
Use Supabase's pooled connection string (recommended for production)

### Test Connection
```python
from sqlalchemy import create_engine
from dotenv import load_dotenv
import os

load_dotenv()
engine = create_engine(os.getenv('DATABASE_URL'))
with engine.connect() as conn:
    print("✅ Database connection successful!")
```
