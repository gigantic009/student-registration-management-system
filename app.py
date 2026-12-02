import os
import sqlite3
import time
from collections import defaultdict
from functools import wraps
from urllib.parse import urlparse
from argon2 import PasswordHasher, exceptions as argon2_exceptions
from pathlib import Path
from flask import Flask, render_template, request, redirect, url_for, flash, session, abort
app=Flask(__name__)
app.config.update(\n SECRET_KEY=os.environ.get("FLASK_SECRET_KEY"),\n SESSION_COOKIE_HTTPONLY=True,\n SESSION_COOKIE_SAMESITE="Lax",\n SESSION_COOKIE_SECURE=os.environ.get("FLASK_COOKIE_SECURE", "false").lower() == "true",\n)\nif not app.config["SECRET_KEY"]:\n raise RuntimeError("Set FLASK_SECRET_KEY in the environment before starting the application.")
DB=Path(__file__).with_name("students.db")
def db():
 c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; return c
def init_db():
 with db() as c:
  c.execute("""CREATE TABLE IF NOT EXISTS students(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, roll TEXT UNIQUE NOT NULL, email TEXT NOT NULL, department TEXT NOT NULL, year TEXT NOT NULL, phone TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
init_db()

PASSWORD_HASHER = PasswordHasher()
LOGIN_ATTEMPTS = defaultdict(list)
LOGIN_WINDOW_SECONDS = 900
LOGIN_MAX_ATTEMPTS = 5

def admin_required(view):
 @wraps(view)
 def wrapped(*args, **kwargs):
  if session.get("is_admin") is not True:
   return redirect(url_for("login", next=request.path))
  return view(*args, **kwargs)
 return wrapped

@app.before_request
def enforce_same_origin():
 if request.method in {"POST", "PUT", "PATCH", "DELETE"}:
  origin = request.headers.get("Origin")
  if origin and urlparse(origin).netloc != request.host:
   abort(403)

@app.after_request
def add_security_headers(response):
 response.headers["X-Content-Type-Options"] = "nosniff"
 response.headers["X-Frame-Options"] = "DENY"
 response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
 response.headers["Content-Security-Policy"] = "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; object-src 'none'; base-uri 'self'; frame-ancestors 'none'"
 response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
 if request.is_secure:
  response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
 return response

@app.route("/login", methods=["GET", "POST"])
def login():
 username = os.environ.get("ADMIN_USERNAME", "")
 password_hash = os.environ.get("ADMIN_PASSWORD_HASH", "")
 if not username or not password_hash:
  abort(503, "Administrator credentials are not configured.")
 if request.method == "POST":
  now = time.time()
  client = request.remote_addr or "unknown"
  LOGIN_ATTEMPTS[client] = [stamp for stamp in LOGIN_ATTEMPTS[client] if now - stamp < LOGIN_WINDOW_SECONDS]
  if len(LOGIN_ATTEMPTS[client]) >= LOGIN_MAX_ATTEMPTS:
   abort(429, "Too many login attempts. Try again later.")
  LOGIN_ATTEMPTS[client].append(now)
  supplied_user = request.form.get("username", "")
  supplied_password = request.form.get("password", "")
  valid = supplied_user == username
  try:
   valid = PASSWORD_HASHER.verify(password_hash, supplied_password) and valid
  except (argon2_exceptions.VerifyMismatchError, argon2_exceptions.VerificationError, argon2_exceptions.InvalidHashError):
   valid = False
  if valid:
   session.clear()
   session["is_admin"] = True
   LOGIN_ATTEMPTS.pop(client, None)
   target = request.args.get("next", "")
   if not target.startswith("/") or target.startswith("//"):
    target = url_for("index")
   return redirect(target)
  flash("Invalid administrator credentials.", "error")
 return """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Administrator login</title><link rel="stylesheet" href="/static/style.css"><main class="main"><section class="panel formpanel"><h1>Administrator login</h1><form method="post"><label>Username<input name="username" autocomplete="username" required maxlength="100"></label><label>Password<input name="password" type="password" autocomplete="current-password" required maxlength="256"></label><button class="btn" type="submit">Sign in</button></form></section></main></html>"""

@app.route("/logout", methods=["POST"])
@admin_required
def logout():
 session.clear()
 return redirect(url_for("login"))
@app.route("/")
@admin_required
def index():
 with db() as c:
  total=c.execute("SELECT COUNT(*) FROM students").fetchone()[0]
  departments=c.execute("SELECT COUNT(DISTINCT department) FROM students").fetchone()[0]
  rows=c.execute("SELECT * FROM students ORDER BY id DESC LIMIT 5").fetchall()
 return render_template("index.html",total=total,departments=departments,recent=rows)
@app.route("/students")
@admin_required
def students():
 q=request.args.get("q","").strip()
 with db() as c:
  rows=c.execute("SELECT * FROM students WHERE name LIKE ? OR roll LIKE ? OR department LIKE ? ORDER BY id DESC", (f"%{q}%",f"%{q}%",f"%{q}%")).fetchall()
 return render_template("students.html",students=rows,q=q)
@app.route("/register",methods=["GET","POST"])
@admin_required
def register():
 if request.method=="POST":
  data=[request.form.get(k,"").strip() for k in ("name","roll","email","department","year","phone")]
  if not all(data[:5]): flash("Please fill in all required fields.","error")
  else:
   try:
    with db() as c: c.execute("INSERT INTO students(name,roll,email,department,year,phone) VALUES(?,?,?,?,?,?)",data)
    flash("Student registered successfully.","success"); return redirect(url_for("students"))
   except sqlite3.IntegrityError: flash("Roll number already exists. Please use a unique roll number.","error")
 return render_template("register.html",student=None)
@app.route("/edit/<int:id>",methods=["GET","POST"])
@admin_required
def edit(id):
 with db() as c: student=c.execute("SELECT * FROM students WHERE id=?",(id,)).fetchone()
 if not student: return redirect(url_for("students"))
 if request.method=="POST":
  data=[request.form.get(k,"").strip() for k in ("name","roll","email","department","year","phone")]
  try:
   with db() as c: c.execute("UPDATE students SET name=?,roll=?,email=?,department=?,year=?,phone=? WHERE id=?",(*data,id))
   flash("Student record updated.","success"); return redirect(url_for("students"))
  except sqlite3.IntegrityError: flash("Roll number must be unique.","error")
 return render_template("register.html",student=student)
@app.route("/delete/<int:id>",methods=["POST"])
@admin_required
def delete(id):
 with db() as c: c.execute("DELETE FROM students WHERE id=?",(id,))
 flash("Student record deleted.","success"); return redirect(url_for("students"))
if __name__=="__main__": app.run(debug=False)