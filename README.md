# DayFlow HRMS

A Human Resource Management System built with FastAPI (backend) and Next.js (frontend).

## Project Structure

- `backend/` - FastAPI application
- `app/` - Next.js frontend (using the app router)
- `components/` - Reusable UI components
- `lib/` - Utility functions and API clients
- `public/` - Static assets

## Backend

The backend is located in the `backend/` directory. It uses FastAPI and SQLAlchemy.

### Setup

1. Install dependencies:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. Set up environment variables:
   Copy `.env.example` to `.env` and adjust as needed.

3. Run the development server:
   ```bash
   uvicorn app.main:app --reload
   ```

## Frontend

The frontend is located in the `app/` directory and uses Next.js 16 with TypeScript.

### Setup

1. Install dependencies:
   ```bash
   pnpm install
   ```

2. Run the development server:
   ```bash
   pnpm dev
   ```

## Database

The application uses SQLite by default. The database file is `dayflow.db` in the backend directory.

## License

This project is part of a hackathon submission.