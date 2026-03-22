# CampusIQ — Your Smart Campus

A full-stack AI-powered student platform that centralizes academic tools, administrative workflows, career guidance, and well-being support into one unified system.

## Features

- AI Study Assistant with RAG (searches your uploaded notes)
- Smart study plan generator based on enrolled subjects
- Assignment tracker with deadline alerts
- Real-time job and internship search
- Well-being tracking with mood and screen time
- Faculty portal for assignment creation
- Notification agent, summarizer agent, fee agent and more
- Mobile responsive design

## Tech Stack

| Layer    | Technology               |
| -------- | ------------------------ |
| Frontend | HTML + CSS + Vanilla JS  |
| Backend  | Python + FastAPI         |
| Database | Supabase (PostgreSQL)    |
| AI       | Groq API (llama-3.3-70b) |
| Agents   | APScheduler              |
| Jobs     | Remotive API (free)      |

## Setup Instructions

### 1. Clone the repository

```bash
git clone https://github.com/your-username/student-os.git
cd student-os
```

### 2. Set up environment variables

```bash
cp .env.example .env
```

Edit `.env` and fill in your keys:

```
GROQ_API_KEY=your_groq_key
SUPABASE_URL=your_supabase_url
SUPABASE_ANON_KEY=your_anon_key
SUPABASE_SERVICE_KEY=your_service_key
```

### 3. Set up Supabase

- Create a new project at supabase.com
- Go to SQL Editor
- Paste and run the contents of `supabase/schema.sql`
- Go to Authentication → Providers → Email → Turn OFF email confirmation

### 4. Install Python dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 5. Run the backend

```bash
cd backend
python -m uvicorn main:app --reload --port 8000
```

### 6. Open the frontend

- Open `frontend/index.html` with Live Server in VSCode
- Or open directly in browser

### 7. First time setup

- Sign up with your email
- Complete the onboarding (3 minutes)
- Select your branch, year and subjects
- Add your skills
- Start using CampusIQ!

## Project Structure

```
student-os/
├── backend/
│   ├── agents/          → 7 AI agents
│   ├── routers/         → API endpoints
│   ├── services/        → Groq + Supabase services
│   ├── rag/             → RAG chat engine
│   ├── models/          → Pydantic schemas
│   └── main.py          → FastAPI entry point
├── frontend/
│   ├── css/style.css    → Global styles
│   ├── js/              → Config, API, Subjects
│   ├── dashboard.html
│   ├── chat.html
│   ├── studyplan.html
│   ├── notes.html
│   ├── career.html
│   ├── jobs.html
│   ├── wellbeing.html
│   ├── faculty.html
│   └── notifications.html
└── supabase/
    └── schema.sql       → Database schema
```

## API Endpoints

Backend runs on `http://localhost:8000`
API docs available at `http://localhost:8000/docs`

## Built for

CampusIQ Hackathon 2026
