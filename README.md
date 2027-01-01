# 🚀 DayFlow

An AI-Powered Human Resource Management System (HRMS) built for hackathons and modern workplaces.

DayFlow streamlines employee management, attendance tracking, leave approvals, payroll management, and AI-powered HR insights through a centralized platform.

---

> **Security note:** this is a hackathon demo. Passwords are not hashed yet and the API does not use signed login tokens, so never enter a real password or real employee data.

## 🔗 Live Demo

- **Frontend:** [odoo-hackathon-dayflow-b4zc-2m8j5u2gr-bhzcode1s-projects.vercel.app](https://odoo-hackathon-dayflow-b4zc-2m8j5u2gr-bhzcode1s-projects.vercel.app/)
- **Backend:** [odoo-hackathon-dayflow-1.onrender.com](https://odoo-hackathon-dayflow-1.onrender.com)

---

## 📌 Features

### 🔐 Authentication & Authorization
- Employee Registration
- HR/Admin Registration
- Email and password login (demo only, see the security note)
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

- Password hashing
- JWT Authentication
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
