# DayFlow HRMS API (Backend)

This is the backend for the DayFlow HRMS API, built with FastAPI and SQLAlchemy.

## Setup Steps

1. **Clone the repository** (if you haven't already)
   ```bash
   git clone <repository-url>
   cd backend
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment**
   - Windows:
     ```bash
     venv\Scripts\activate
     ```
   - Unix or MacOS:
     ```bash
     source venv/bin/activate
     ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Set up environment variables**
   Create a `.env` file in the `backend` directory based on the provided `.env.example`:
   ```bash
   cp .env.example .env
   ```
   Then edit `.env` to set your desired configuration (e.g., database URL).

   By default, the application uses a SQLite database file `dayflow.db` in the backend directory.

## Run Locally

To start the development server with auto-reload:

```bash
uvicorn app.main:app --reload
```

The server will be available at <http://127.0.0.1:8000>.

## API List

Once the server is running, you can view the interactive API documentation (Swagger UI) at:

- **Swagger UI:** <http://127.0.0.1:8000/docs>
- **ReDoc:** <http://127.0.0.1:8000/redoc>

### Available Endpoints

#### Authentication
- `POST /auth/register` - Register a new user

#### Attendance
- `POST /attendance/checkin` - Check in for the day
- `POST /attendance/checkout` - Check out for the day
- `GET /attendance/me?user_id={user_id}` - Get attendance records for a user

#### Leave Management (User)
- `POST /leave/apply` - Apply for a leave request
- `GET /leave/me/{user_id}` - Get leave requests for a user
- `PUT /leave/approve/{leave_id}` - Approve a leave request (user endpoint)

#### Admin Leave Management
- `GET /admin/leaves/` - Get all leave requests
- `PUT /admin/leaves/{leave_id}/approve` - Approve a leave request (admin)
- `PUT /admin/leaves/{leave_id}/reject` - Reject a leave request (admin)

#### AI Payroll Anomaly Scanner
- `GET /ai/payroll-audit` - Scan for attendance anomalies before payroll processing

#### Dashboard
- `GET /` - Home endpoint (returns a welcome message)
- `GET /health` - Health check endpoint

## Deployment Steps

### Using Render.com

1. **Create a new Web Service** on Render and connect your repository.
2. **Set the build command** to: `pip install -r requirements.txt`
3. **Set the start command** to: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
4. **Add environment variables** in the Render dashboard:
   - `DATABASE_URL`: For production, you can use a PostgreSQL database. For example:
     ```
     postgresql://user:password@host:port/database
     ```
   - For SQLite (not recommended for production due to ephemeral filesystem), you can keep the default.

5. **Deploy** the service.

### Using Railway

1. **Create a new Railway project** and connect your repository.
2. **Set the start command** to: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
3. **Add environment variables** in the Railway dashboard:
   - `DATABASE_URL`: As above.
4. **Deploy**.

## Notes

- The application uses SQLAlchemy with SQLite by default. For production, consider using a more robust database like PostgreSQL.
- The `.env` file should not be committed to version control. It is already ignored by the `.gitignore` (if present) or should be added to `.gitignore`.
- Ensure that the `dayflow.db` file is persisted if using SQLite in production (e.g., by using a persistent disk or external database).

## License

This project is licensed under the MIT License.