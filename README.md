# AI Cloud Cost Detective

An AI-powered platform to analyze AWS resources and identify cost optimization opportunities using Gemini.

## 🚀 Quick Features

✅ **User Authentication** - JWT-based auth with email/password
✅ **AWS Resource Scanning** - EC2, EBS, Elastic IPs, RDS, S3 via Boto3
✅ **AI Cost Analysis** - Powered by Gemini
✅ **Live Progress Updates** - WebSocket-based real-time tracking
✅ **Analysis History** - Persistent storage in PostgreSQL
✅ **Beautiful UI** - Dark-themed React frontend with Tailwind CSS
✅ **Cost Optimization** - Actionable recommendations with AWS CLI commands

## 📋 Quick Start

### Backend Setup
```bash
cd backend
cp .env.example .env
# Edit .env with your credentials
pip install -r requirements.txt
python main.py  # Runs on http://localhost:8000
```

### Frontend Setup
```bash
cd frontend
npm install
npm run dev  # Runs on http://localhost:5173
```

### Environment Variables (Backend .env)
```env
GEMINI_API_KEY=AQ-...
AWS_ACCESS_KEY_ID=AKIA...
AWS_SECRET_ACCESS_KEY=...
AWS_DEFAULT_REGION=us-east-1
DATABASE_URL=postgresql://user:password@localhost:5432/costdetective
JWT_SECRET=your-secret-key-change-this-in-production
```

## 🏗️ Architecture

```
React Frontend (Login → Dashboard → Analysis → Report)
        ↓
FastAPI Backend (Auth, AWS Scanner, AI Analyzer)
        ↓
PostgreSQL Database (Users, Analysis History)
        ↓
AWS (Boto3) + Gemini API
```

## 📁 Project Structure

```
backend/
├── main.py           # FastAPI application
├── aws_scanner.py    # AWS resource scanner
├── ai_analyzer.py    # Gemini integration
├── db.py             # PostgreSQL handler
└── requirements.txt

frontend/
├── src/
│   ├── pages/       # Login, Dashboard, Report, History
│   ├── components/  # Navbar, ProgressTracker
│   └── styles/      # Tailwind CSS
├── package.json
└── vite.config.ts
```

## 🔄 Request Flow

1. **Authentication** → User → FastAPI Auth → JWT Token
2. **Region Selection** → Frontend → Backend
3. **Resource Scanning** → Python → Boto3 → AWS
4. **Live Updates** → FastAPI WebSocket → React Progress Tracker
5. **AI Analysis** → Gemini API → Cost Recommendations
6. **Data Storage** → PostgreSQL → Analysis History
7. **Report Display** → React → Formatted Results & CLI Commands

## 🎯 Key Endpoints

**Auth:**
- `POST /api/auth/signup` - Register
- `POST /api/auth/login` - Login

**Analysis:**
- `GET /api/regions` - List AWS regions
- `POST /api/analyze` - Analyze resources
- `GET /api/history` - Get past analyses
- `GET /api/analysis/{id}` - Get analysis details

**WebSocket:**
- `WS /ws/progress/{analysis_id}` - Live progress

## 🛡️ Security

- JWT authentication with bcrypt password hashing
- CORS configured for localhost (update for production)
- SSL support for PostgreSQL connections
- AWS credentials via environment variables
- Secure API key management for Gemini

## 📊 Technologies

**Frontend:** React, TypeScript, Tailwind CSS, Vite, React Router
**Backend:** FastAPI, Python, Boto3, Gemini, asyncpg
**Database:** PostgreSQL
**Auth:** JWT, bcrypt

## 🚀 Deployment Notes

- Backend: Deploy FastAPI with Uvicorn or Gunicorn
- Frontend: Build with `npm run build`, serve static files
- Database: Use managed PostgreSQL (AWS RDS, Azure Database, etc.)
- Env vars: Configure all `.env` values before deployment