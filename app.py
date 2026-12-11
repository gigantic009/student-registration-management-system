import os
import re
import secrets
import sqlite3
from pathlib import Path
from flask import Flask, render_template, request, redirect, url_for, flash, session, abort
app=Flask(__name__)
app.secret_key = os.environ.get("SRMS_SECRET_KEY") or secrets.token_hex(32)
if not os.environ.get("SRMS_SECRET_KEY"):
    app.logger.warning("SRMS_SECRET_KEY is unset; sessions will not survive restarts. Set a persistent secret before deployment.")
DB=Path(__file__).with_name("students.db")
def db():
 c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; return c
def init_db():
 with db() as c:
  c.execute("""CREATE TABLE IF NOT EXISTS students(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, roll TEXT UNIQUE NOT NULL, email TEXT NOT NULL, department TEXT NOT NULL, year TEXT NOT NULL, phone TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
init_db()

@app.before_request
def csrf_protection():
    session.setdefault("csrf_token", secrets.token_urlsafe(32))
    if request.method == "POST":
        supplied = request.form.get("csrf_token", "")
        if not secrets.compare_digest(supplied, session["csrf_token"]):
            abort(403, description="Invalid or missing CSRF token.")

@app.after_request
def security_headers(response):
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "no-referrer")
    response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
    response.headers.setdefault("Cache-Control", "no-store, private")
    return response

@app.route("/privacy")
def privacy():
    return render_template("privacy.html")

@app.route("/")
def index():
 with db() as c:
  total=c.execute("SELECT COUNT(*) FROM students").fetchone()[0]
  departments=c.execute("SELECT COUNT(DISTINCT department) FROM students").fetchone()[0]
  rows=c.execute("SELECT * FROM students ORDER BY id DESC LIMIT 5").fetchall()
 return render_template("index.html",total=total,departments=departments,recent=rows)
@app.route("/students")
def students():
 q=request.args.get("q","").strip()
 with db() as c:
  rows=c.execute("SELECT * FROM students WHERE name LIKE ? OR roll LIKE ? OR department LIKE ? ORDER BY id DESC", (f"%{q}%",f"%{q}%",f"%{q}%")).fetchall()
 return render_template("students.html",students=rows,q=q)
@app.route("/register",methods=["GET","POST"])
def register():
 if request.method=="POST":
  data=[request.form.get(k,"").strip() for k in ("name","roll","email","department","year","phone")]
  if not all(data[:5]): flash("Please fill in all required fields.","error")
  elif len(data[0]) > 100 or len(data[1]) > 40 or len(data[2]) > 254 or len(data[3]) > 80 or len(data[4]) > 20 or len(data[5]) > 25:
   flash("Please keep each field within its allowed length.","error")
  elif not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", data[2]):
   flash("Please enter a valid email address.","error")
  elif data[5] and not re.fullmatch(r"[0-9+()\-\s]{7,25}", data[5]):
   flash("Please enter a valid phone number.","error")
  else:
   try:
    with db() as c: c.execute("INSERT INTO students(name,roll,email,department,year,phone) VALUES(?,?,?,?,?,?)",data)
    flash("Student registered successfully.","success"); return redirect(url_for("students"))
   except sqlite3.IntegrityError: flash("Roll number already exists. Please use a unique roll number.","error")
 return render_template("register.html",student=None)
@app.route("/edit/<int:id>",methods=["GET","POST"])
def edit(id):
 with db() as c: student=c.execute("SELECT * FROM students WHERE id=?",(id,)).fetchone()
 if not student: return redirect(url_for("students"))
 if request.method=="POST":
  data=[request.form.get(k,"").strip() for k in ("name","roll","email","department","year","phone")]
  if not all(data[:5]) or len(data[0]) > 100 or len(data[1]) > 40 or len(data[2]) > 254 or len(data[3]) > 80 or len(data[4]) > 20 or len(data[5]) > 25 or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", data[2]) or (data[5] and not re.fullmatch(r"[0-9+()\-\s]{7,25}", data[5])):
   flash("Please check required fields, lengths, email and phone format.","error")
   return render_template("register.html",student=student)
  try:
   with db() as c: c.execute("UPDATE students SET name=?,roll=?,email=?,department=?,year=?,phone=? WHERE id=?",(*data,id))
   flash("Student record updated.","success"); return redirect(url_for("students"))
  except sqlite3.IntegrityError: flash("Roll number must be unique.","error")
 return render_template("register.html",student=student)
@app.route("/delete/<int:id>",methods=["POST"])
def delete(id):
 with db() as c: c.execute("DELETE FROM students WHERE id=?",(id,))
 flash("Student record deleted.","success"); return redirect(url_for("students"))
if __name__=="__main__": app.run(debug=True)