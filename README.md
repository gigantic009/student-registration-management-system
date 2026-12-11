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
4. `python app.py`
5. Visit http://127.0.0.1:5000

Database is created automatically as `students.db`.

## Deployment
Deploy using Railway: https://railway.com/new (connect this GitHub repository and deploy).

## License
MIT

## Privacy and security improvements

- Student registration/edit/delete POST forms now use a session-bound CSRF token.
- Baseline security response headers and private/no-store caching are set.
- Student field lengths, email format and optional phone format are validated server-side.
- `/privacy` explains what the demo stores and warns that it currently lacks authentication and role-based access controls.

**Production warning:** Do not use real student data on a public deployment until authentication, authorization, secure deployment configuration, backups/retention and applicable institutional privacy requirements are addressed. Set `SRMS_SECRET_KEY` to a long random secret in the deployment environment.
