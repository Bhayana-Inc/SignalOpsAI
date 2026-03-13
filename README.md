# SignalOps AI - Incident Response Copilot

An AI-powered copilot for incident response and operations, demonstrating production-quality RAG (Retrieval-Augmented Generation), evaluation-driven development, and human-in-the-loop feedback systems.

## Overview

SignalOps AI helps operations teams diagnose incidents faster by:
- **Context-aware chat** - Answers grounded in runbooks and past incidents
- **Diagnostic suggestions** - Ranked root cause hypotheses with actionable next steps
- **Incident summaries** - Auto-generated status updates, handoffs, and postmortems
- **Quality metrics** - Real-time evaluation of retrieval precision, answer quality, and latency

## Technology Stack

### Backend
- **FastAPI** - High-performance API framework
- **OpenAI** - LLM providers
- **OpenAI Embeddings** - Text vectorization
- **Vector Store** - In-memory (MVP) → pgvector (production)
- **Pydantic** - Schema validation

### Frontend
- **Next.js 14** - React framework with App Router
- **TypeScript** - Type safety
- **Tailwind CSS** - Styling
- **Recharts** - Evaluation metrics visualization

### Data
- **Synthetic incident dataset** - Realistic incident history
- **Runbook library** - Operational documentation
- **Hybrid search** - Semantic + keyword matching
- **Reranking** - Improved retrieval precision

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- API key from [OpenAI](https://platform.openai.com)

### 1. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your API keys:
# OPENAI_API_KEY
# - Set LLM_PROVIDER to "openai"

# Initialize vector store with data
python init_data.py

# Start backend server
python main.py
```

Backend will run at `http://localhost:8000`

### 2. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend will run at `http://localhost:3001`

### 3. Access the Application

Open your browser to:
- **Home**: http://localhost:3001
- **Chat Interface**: http://localhost:3001/chat
- **Evaluation Dashboard**: http://localhost:3001/dashboard
- **Incident Summaries**: http://localhost:3001/incidents
- **API Docs**: http://localhost:8000/docs