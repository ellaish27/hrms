# Lavisco HRMS (Full Project)
## Stack
- Backend: Flask (Python)
- Frontend: HTML / CSS / JavaScript
- Database: MySQL
- Real-time push: Flask-SocketIO

## What's included
- Backend skeleton with models, routes (auth, employees, leave, notifications)
- Frontend static pages (login, dashboard)
- SQL schema (schema.sql)
- .env.example showing environment variables
- Socket.IO based push notifications (internal only)

## Setup (local)
1. Install Python 3.10+
2. Create virtualenv and install requirements:
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
3. Create MySQL database using `schema.sql`
4. Copy `.env.example` to `.env` and set `SQLALCHEMY_DATABASE_URI`
5. Run the app:
   ```bash
   export FLASK_APP=app.py
   flask run
   ```
   or:
   ```bash
   python app.py
   ```
6. Open http://localhost:5000

## Notes
- Email sending was removed for the initial release. Push notifications are internal via Socket.IO.
- Admin and HR users must be created directly in the `users` table for initial access.
