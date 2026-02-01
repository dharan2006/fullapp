# AI Document Intelligence Platform - Local Development

This guide explains how to run the platform locally on your machine, using Docker only for the Neo4j database.

## 🏗️ Architecture
- **Database**: Neo4j (Docker)
- **Backend**: FastAPI (Python)
- **Frontend**: Next.js (Node.js)
- **LLM**: Ollama (Running locally on your laptop)

---

## 🚀 Setup Steps

### 1. Database (Docker)
Neo4j is managed by Docker Compose. To start it:
```powershell
docker-compose up -d
```
*Access Neo4j Browser at: [http://localhost:7474](http://localhost:7474) (User: `neo4j`, Pass: `password`)*

### 2. LLM (Ollama)
Ensure Ollama is running on your machine:
```powershell
ollama pull llama3:latest
```

### 3. Backend (FastAPI)
Navigate to the `backend` folder and set up a virtual environment:

```powershell
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
python main.py
```
*Backend will be available at: [http://localhost:8000](http://localhost:8000)*

### 4. Frontend (Next.js)
Navigate to the `frontend` folder and start the development server:

```powershell
cd frontend
npm install
npm run dev
```
*Frontend will be available at: [http://localhost:3000](http://localhost:3000)*

---

## 📋 Environment Configuration
The system is pre-configured to look for:
- Neo4j at `bolt://localhost:7687`
- Ollama at `http://localhost:11434`
- Backend API at `http://localhost:8000`
