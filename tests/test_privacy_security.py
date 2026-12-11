import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import app as srms


def test_post_without_csrf_token_is_rejected():
    client = srms.app.test_client()
    response = client.post("/register", data={"name": "Test User"})
    assert response.status_code == 403


def test_security_headers_and_privacy_notice(tmp_path, monkeypatch):
    monkeypatch.setattr(srms, "DB", tmp_path / "students.sqlite3")
    srms.init_db()
    client = srms.app.test_client()

    response = client.get("/privacy")
    assert response.status_code == 200
    assert b"does not implement authentication" in response.data
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert response.headers["Cache-Control"] == "no-store, private"


def test_registration_rejects_invalid_email_after_csrf(tmp_path, monkeypatch):
    monkeypatch.setattr(srms, "DB", tmp_path / "students.sqlite3")
    srms.init_db()
    client = srms.app.test_client()
    client.get("/register")
    with client.session_transaction() as session:
        token = session["csrf_token"]
    response = client.post("/register", data={
        "csrf_token": token,
        "name": "Demo Student",
        "roll": "R-101",
        "email": "not-an-email",
        "department": "Information Technology",
        "year": "1st Year",
        "phone": "",
    })
    assert response.status_code == 200
    with sqlite3.connect(srms.DB) as connection:
        assert connection.execute("SELECT COUNT(*) FROM students").fetchone()[0] == 0
