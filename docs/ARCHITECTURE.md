# DayFlow HRMS Architecture

## Overview

DayFlow HRMS is a full-stack application consisting of a FastAPI backend and a Next.js frontend.

## Backend Architecture

- **Framework**: FastAPI
- **Database**: SQLAlchemy with SQLite (default)
- **Authentication**: JWT-based authentication (using passlib for hashing)
- **Modules**:
  - User management
  - Employee profiles
  - Attendance tracking
  - Leave management
  - Payroll
  - Notifications
  - Analytics and reporting
  - AI-powered features (separate module)

## Frontend Architecture

- **Framework**: Next.js 16 (App Router)
- **Styling**: Tailwind CSS
- **Components**: Reusable components in `components/` directory
- **State Management**: React hooks and context (if applicable)
- **API Communication**: Axios or fetch for REST API calls

## Data Flow

1. Frontend makes HTTP requests to backend API endpoints.
2. Backend processes requests, interacts with database, and returns JSON responses.
3. Frontend updates UI based on API responses.

## Deployment

The application is configured for deployment on Render.com (see `render.yaml`).

- Backend: Python service
- Frontend: Next.js static export or Node.js server

## Dependencies

### Backend
- FastAPI
- Uvicorn
- SQLAlchemy
- Pydantic
- Passlib
- Others (see `backend/requirements.txt`)

### Frontend
- Next.js
- React
- Tailwind CSS
- Axios
- Others (see `package.json`)