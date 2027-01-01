# 🚀 DayFlow

An AI-Powered Human Resource Management System (HRMS) built for hackathons and modern workplaces.

DayFlow streamlines employee management, attendance tracking, leave approvals, payroll management, and AI-powered HR insights through a centralized platform.

---

> **Status: hackathon demo.** Sign-in, access control and attendance check-in work in the web app. The People, Time off, Payroll and Reports screens are placeholders, although their API routes exist. Please don't enter real employee data: there is no email verification or login rate limiting yet.

## 🔗 Live Demo

- **Frontend:** [odoo-hackathon-dayflow-b4zc-2m8j5u2gr-bhzcode1s-projects.vercel.app](https://odoo-hackathon-dayflow-b4zc-2m8j5u2gr-bhzcode1s-projects.vercel.app/)
- **Backend:** [odoo-hackathon-dayflow-1.onrender.com](https://odoo-hackathon-dayflow-1.onrender.com)

---

## 📌 Features

### 🔐 Authentication & Authorization
- Employee Registration
- HR/Admin Registration (needs an invite code)
- Email and password login with hashed passwords (Argon2) and signed, expiring tokens
- Role-Based Access Control
- Session Management

### 📊 Dashboard
#### Employee Dashboard
- Attendance Overview
- Leave Status
- Payroll Summary
- Profile Access

#### HR/Admin Dashboard
- Employee Statistics
- Attendance Overview
- Leave Approval Panel
- Payroll Insights
- AI Recommendations

---

## 👤 Employee Profile Management

### Employee
- View Profile
- Update Personal Details
- Upload Profile Information

### HR/Admin
- View All Employees
- Manage Employee Information

---

## ⏰ Attendance Management

### Features
- Check In
- Check Out
- Daily Attendance Tracking
- Attendance History
- Attendance Reports

### Status Types
- Present
- Absent
- Half-Day
- Leave

---

## 📝 Leave Management

### Employee
- Apply Leave
- View Leave History
- Track Leave Status

### HR/Admin
- View Leave Requests
- Approve Leave
- Reject Leave
- Add Remarks

### Leave Status
- Pending
- Approved
- Rejected

---

## 💰 Payroll Management

### Employee
- View Salary Details
- Payroll Summary

### HR/Admin
- Create Payroll Records
- Update Salary Structures
- Manage Payroll Information
- Payroll Reports

---

## 🤖 AI Features

### AI Payroll Audit
Analyzes payroll data and detects:
- Salary anomalies
- Payroll inconsistencies
- Risk indicators

### AI Leave Approval Score
Provides AI recommendations based on:
- Attendance Percentage
- Previous Leave History
- Leave Duration
- Employee Role

Recommendation Types:
- Approve
- Review
- Reject

---

## 📈 Reports & Analytics

- Attendance Reports
- Leave Reports
- Payroll Reports
- Employee Statistics
- HR Insights Dashboard

---

# 🏗️ Tech Stack

## Frontend
- Next.js
- React
- TypeScript
- Tailwind CSS
- Framer Motion
- Axios

## Backend
- FastAPI
- SQLAlchemy
- SQLite
- Pydantic

## Deployment
- Vercel (Frontend)
- Render (Backend)

---

# 📂 Project Structure

```bash
DayFlow/
│
├── app/                 # Next.js frontend pages
├── components/          # Reusable UI components
├── lib/                 # API services & utilities
├── public/              # Static assets
│
├── backend/
│   ├── app/
│   │   ├── routes/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── database.py
│   │   └── main.py
│   │
│   └── requirements.txt
│
└── README.md
```

---

# ⚙️ Installation

## Clone Repository

```bash
git clone <repository-url>
cd DayFlow
```

---

## Backend Setup

```bash
cd backend

pip install -r requirements.txt

uvicorn app.main:app --reload
```

Backend runs at:

```text
http://127.0.0.1:8000
```

Swagger Documentation:

```text
http://127.0.0.1:8000/docs
```

---

## Frontend Setup

```bash
npm install

npm run dev
```

Frontend runs at:

```text
http://localhost:3000
```

---

# 🔧 Environment Variables

Create `.env.local`

```env
NEXT_PUBLIC_API_URL=http://127.0.0.1:8000
```

The backend reads these settings:

| Variable | Purpose |
|---|---|
| `JWT_SECRET` | Signs login tokens. At least 32 characters. Without it, everyone is signed out on restart |
| `HR_INVITE_CODE` | Required to create an HR account. Without it, HR sign-up is closed |
| `CORS_ORIGINS` | Website addresses allowed to call the API |

See [backend/.env.example](backend/.env.example) for the full list.

For production:

```env
NEXT_PUBLIC_API_URL=https://odoo-hackathon-dayflow-1.onrender.com
```

---

# 📡 API Modules

## Auth
- POST /auth/register
- POST /auth/login

## Attendance
- POST /attendance/checkin
- POST /attendance/checkout
- GET /attendance/me

## Leave
- POST /leave/apply
- GET /leave/me
- PUT /leave/approve

## Dashboard
- GET /dashboard/stats

## Employee Profile
- GET /profile/me
- PUT /profile/update
- GET /profile/employees

## Payroll
- POST /payroll/create
- GET /payroll/me
- GET /payroll/all
- PUT /payroll/update

## AI
- GET /ai/payroll-audit
- GET /ai/leave-approval-score

## Reports
- Attendance Reports
- Leave Reports
- Payroll Reports

---

# 🚀 Future Enhancements

- Login rate limiting
- Email Verification
- Face Recognition Attendance
- Biometric Integration
- AI Chatbot HR Assistant
- Automated Payroll Processing
- Mobile Application
- Cloud Database Support

---

# 👨‍💻 Team

Developed as a Hackathon Project

**Project Name:** DayFlow HRMS

Empowering workplaces through AI-driven HR management.
