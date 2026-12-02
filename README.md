# Student Registration and Management System (SRMS)

A full-stack student records management mini-project built using HTML, CSS, Python Flask and SQLite.

## Features
- Register student records
- Browse/search by name, roll or department
- Edit and delete records
- Dashboard counts and recent entries
- Form validation and duplicate roll-number handling
- Responsive layout

## Tech stack
Python · Flask · SQLite · HTML · CSS · Jinja templates

## Run locally
1. Install Python 3.10+
2. `python -m venv .venv` and activate it
3. `pip install -r requirements.txt`
4. Configure administrator credentials in the environment (never commit them):
   - `FLASK_SECRET_KEY`: a long random secret (for example, `python -c "import secrets; print(secrets.token_urlsafe(48))"`)
   - `ADMIN_USERNAME`: administrator login name
   - `ADMIN_PASSWORD_HASH`: Argon2id password hash generated with `python -c "from argon2 import PasswordHasher; print(PasswordHasher().hash(input('Password: ')))"`
   - Set `FLASK_COOKIE_SECURE=true` when serving over HTTPS.
5. `python app.py`
6. Visit http://127.0.0.1:5000/login

Database is created automatically as `students.db`.

## Deployment
Deploy using Railway: https://railway.com/new (connect this GitHub repository and deploy).

## License
MIT

## Security

The application requires an administrator session for student records and management routes. Login attempts are rate-limited in process memory, passwords are verified using Argon2, session cookies are HttpOnly and SameSite, and security response headers are applied. Set a unique `FLASK_SECRET_KEY`, `ADMIN_USERNAME`, and Argon2 `ADMIN_PASSWORD_HASH` through deployment environment variables. Never commit these values. Use HTTPS and set `FLASK_COOKIE_SECURE=true` in production. The login limiter is process-local; use a shared rate-limit store before running multiple application workers.
