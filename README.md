# SmartTrackAI

AI-Driven KPI, Performance & Agile Intelligence Platform

## 🏗️ Architecture

```
├── frontend/         # Next.js 14 + TypeScript
├── backend/          # NestJS + Prisma
├── ai-engine/        # FastAPI + ML Models
└── datasets/         # Training data
```

## 🚀 Quick Start

### Prerequisites
- Node.js 18+
- Python 3.11+
- PostgreSQL
- Docker (optional)

### Development Setup

```bash
# 1. Install dependencies
cd frontend && npm install
cd ../backend && npm install
cd ../ai-engine && pip install -r requirements.txt

# 2. Setup database
cd backend && npx prisma migrate dev

# 3. Start services
# Terminal 1: Frontend
cd frontend && npm run dev

# Terminal 2: Backend
cd backend && npm run start:dev

# Terminal 3: AI Engine
cd ai-engine && uvicorn app.main:app --reload
```

## 🎯 Features

- **Role-based dashboards** (Admin, Manager, Employee)
- **AI Predictions** with SHAP explainability
  - HR Attrition (Random Forest)
  - Performance Risk
  - Sprint Velocity (ARIMA)
- **KPI Management** with configurable targets
- **Dark/Light mode** toggle

## 📊 ML Models

| Model | Purpose | Algorithm |
|-------|---------|-----------|
| Attrition | Employee turnover risk | Random Forest |
| Performance | Underperformance detection | Random Forest |
| Velocity | Sprint capacity forecast | ARIMA |

## 🔒 Security

- JWT authentication
- Role-based access control
- SHAP explanations for transparency
