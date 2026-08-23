# Deployment Instructions

This document provides instructions for deploying the DayFlow HRMS application.

## Backend (FastAPI)

1. Install dependencies:
   cd backend
   pip install -r requirements.txt

2. Set environment variables:
   Copy .env.example to .env and fill in the values.

3. Run the server:
   uvicorn app.main:app --host 0.0.0.0 --port 8000

## Frontend (Next.js)

1. Install dependencies:
   npm install

2. Run the development server:
   npm run dev

3. For production build:
   npm run build
   npm start

## Deployment

The application can be deployed to any platform that supports Node.js and Python, such as Render, Heroku, AWS, etc.

See render.yaml for Render-specific configuration.

