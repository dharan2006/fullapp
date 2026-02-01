# Pi One - Meeting Intelligence Platform

> **Universal Meeting Intelligence** - AI-powered transcript analysis and insights

![Version](https://img.shields.io/badge/version-2.0.0-blue)
![Python](https://img.shields.io/badge/python-3.11+-green)
![Node](https://img.shields.io/badge/node-18+-green)

## 🚀 Overview

Pi One is a production-ready meeting intelligence platform that automatically analyzes meeting transcripts using AI, extracts actionable insights, and delivers beautiful reports via email.

### Key Features

✅ **AI-Powered Analysis** - Uses Llama 3 (via Ollama) for intelligent transcript analysis  
✅ **Knowledge Graph Visualization** - Interactive mind maps and relationship graphs  
✅ **Automatic Action Items** - Extracts tasks and assigns to participants  
✅ **Decision Tracking** - Captures all decisions made during meetings  
✅ **Email Reports** - Automatic delivery of interactive reports  
✅ **Secure Sharing** - Time-limited share links with token authentication  
✅ **Real-time Processing** - Background task queue with Celery/Redis  

## 📁 Project Structure

```
fullApp/
├── meeting-intelligence/     # Backend API & Frontend
│   ├── api/                  # FastAPI routes and middleware
│   ├── services/             # Business logic services
│   ├── database/             # SQLAlchemy models & connection
│   ├── frontend/             # React/Vite frontend
│   └── config/               # Settings & configuration
│
├── meet-main/                # LiveKit Video Conference
│   ├── app/                  # Next.js pages
│   └── lib/                  # Utilities & components
│
├── agent-starter-python-main/ # LiveKit AI Agent
│   └── src/                  # Transcription agent
│
└── start_all.bat             # Launch entire platform
```

## 🛠️ Tech Stack

| Component | Technology |
|-----------|------------|
| Backend API | FastAPI 0.100+ |
| Frontend | React 18 + Vite |
| AI/LLM | Ollama (Llama 3) |
| Task Queue | Celery + Redis |
| Database | SQLite (dev) / PostgreSQL (prod) |
| Graph DB | Neo4j (optional) |
| Video | LiveKit |

## 📦 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- Redis Server
- Ollama with Llama 3 model

### 1. Clone & Setup

```bash
cd fullApp/meeting-intelligence

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env
```

### 2. Configure Environment

Edit `.env` with your settings:

```env
APP_ENV=development
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3:latest
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```

### 3. Start Services

```bash
# Terminal 1: Start Redis
redis-server

# Terminal 2: Start Celery Worker
celery -A celery_app worker --loglevel=info

# Terminal 3: Start API
uvicorn api.main:app --reload --port 8000

# Terminal 4: Start Frontend
cd frontend && npm install && npm run dev
```

Or use the batch file:
```bash
start_all.bat
```

### 4. Access

- **Frontend**: http://localhost:5174
- **API Docs**: http://localhost:8000/api/docs
- **Health Check**: http://localhost:8000/health

## 📡 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/meetings/analyze` | POST | Upload & analyze transcript |
| `/api/v1/meetings/{id}` | GET | Get meeting report |
| `/api/v1/meetings/{id}/share` | POST | Generate share link |
| `/api/v1/meetings/` | GET | List all meetings |
| `/api/v1/meetings/{id}` | DELETE | Delete meeting |
| `/api/v1/health` | GET | Health check |

## 🔒 Security

- Rate limiting (100 requests/minute per IP)
- Token-based share links with expiration
- CORS configured for known origins
- Input validation on all endpoints

## 🏭 Production Deployment

1. Set `APP_ENV=production` in `.env`
2. Configure PostgreSQL database
3. Set a secure `SECRET_KEY`
4. Configure SMTP for email delivery
5. Use a process manager (PM2, systemd)
6. Put behind a reverse proxy (Nginx)

## 📧 Email Configuration

For Gmail:
1. Enable 2-Factor Authentication
2. Create an App Password at https://myaccount.google.com/apppasswords
3. Use the App Password in `SMTP_PASSWORD`

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details.

---

**Built with ❤️ using FastAPI, React, and AI**
