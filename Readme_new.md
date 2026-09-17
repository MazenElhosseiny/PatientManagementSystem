# Patient Management System (PMS)

A full-stack patient management system originally built as a desktop app (Python, Tkinter, MySQL) and migrated into a web application (Flask REST API + React frontend) with JWT authentication and server-side role-based access control.

I've worked in healthcare for years, most recently as a Certified Prosthetist/Orthotist, and have used a lot of different patient management systems along the way. This project started as a way to build one of my own — and later became a chance to practice migrating a desktop application into a proper multi-user web application.

## Tech Stack

**Backend:** Python, Flask, MySQL (stored procedures), PyJWT, bcrypt
**Frontend:** React, Vite
**Auth:** JWT-based sessions with role claims (`PCC` / `Clinician`)

## Advanced Feature: Role-Based Access Control

Two roles exist in the system:

- **PCC (Office Staff):** can add patients, schedule/cancel appointments, and view the pending charges report.
- **Clinician:** can view their own appointments and edit appointment notes.

In the original Tkinter version, RBAC was enforced by disabling buttons in the UI based on the logged-in user's role. During the web migration, this was rebuilt as real server-side enforcement — every protected Flask route checks the caller's role from their JWT via a `@require_role(...)` decorator, so access control no longer depends on trusting the client.

## Security Notes

- Passwords are hashed with bcrypt. The original desktop version stored passwords in plaintext; this was identified and fixed during the migration (see `backend/migrations/001_add_password_hash.sql` and `backend/scripts/migrate_passwords.py`).
- Database credentials and the JWT signing secret are read from environment variables (`.env`, untracked) rather than being passed around in application code or hardcoded.

## Features

- **Authentication:** JWT-based login, with sign-out clearing the session client-side.
- **Appointment Scheduling:** double-booking prevention for both patients and clinicians.
- **Patient Records:** add new patients with validation.
- **Clinician Notes:** clinicians can edit notes on their own appointments.
- **Reporting:** pending charges summary (PCC only).

## Project Structure

```
pms-web/
├── backend/
│   ├── app.py              # Flask entrypoint
│   ├── config.py           # env-based configuration
│   ├── db.py                # MySQL connection pooling
│   ├── auth.py              # JWT issuing + RBAC decorators
│   ├── bll.py / dal.py      # business logic / data access
│   ├── routes/               # one blueprint per resource
│   ├── migrations/           # SQL migration for password hashing
│   └── scripts/              # one-time password migration script
└── frontend/
    └── src/
        ├── components/       # Login, Dashboard, Header
        └── api.js            # auth + fetch helpers
```

## Running Locally

**Backend:**
```
cd backend
cp .env.example .env      # fill in your MySQL password + a JWT secret
pip install -r requirements.txt
python app.py
```

**Frontend:**
```
cd frontend
npm install
npm run dev
```

Then visit the printed local URL (typically `http://localhost:5173`).

## Demo Login

Seed accounts are created by the SQL schema for local testing:

| Role | Username |
|------|----------|
| PCC (Admin) | rnunez |
| Clinician | melhosseiny |
| Clinician | grangel |
| Clinician | wlee |

(Passwords are set locally when you run the schema — see `backend/PMS.sql`.)