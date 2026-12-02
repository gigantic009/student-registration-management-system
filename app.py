import os
import sqlite3
from pathlib import Path
from flask import Flask, render_template, request, redirect, url_for, flash
app=Flask(__name__)
app.config.update(\n SECRET_KEY=os.environ.get("FLASK_SECRET_KEY"),\n SESSION_COOKIE_HTTPONLY=True,\n SESSION_COOKIE_SAMESITE="Lax",\n SESSION_COOKIE_SECURE=os.environ.get("FLASK_COOKIE_SECURE", "false").lower() == "true",\n)\nif not app.config["SECRET_KEY"]:\n raise RuntimeError("Set FLASK_SECRET_KEY in the environment before starting the application.")
DB=Path(__file__).with_name("students.db")
def db():
 c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; return c
def init_db():
 with db() as c:
  c.execute("""CREATE TABLE IF NOT EXISTS students(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, roll TEXT UNIQUE NOT NULL, email TEXT NOT NULL, department TEXT NOT NULL, year TEXT NOT NULL, phone TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
init_db()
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
  try:
   with db() as c: c.execute("UPDATE students SET name=?,roll=?,email=?,department=?,year=?,phone=? WHERE id=?",(*data,id))
   flash("Student record updated.","success"); return redirect(url_for("students"))
  except sqlite3.IntegrityError: flash("Roll number must be unique.","error")
 return render_template("register.html",student=student)
@app.route("/delete/<int:id>",methods=["POST"])
def delete(id):
 with db() as c: c.execute("DELETE FROM students WHERE id=?",(id,))
 flash("Student record deleted.","success"); return redirect(url_for("students"))
if __name__=="__main__": app.run(debug=False)