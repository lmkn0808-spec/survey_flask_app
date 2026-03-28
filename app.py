from flask import Flask, render_template, request, redirect, url_for, session, flash, send_file
import sqlite3
from pathlib import Path
from datetime import datetime
import csv
import io

app = Flask(__name__)
app.secret_key = "change-this-secret-key"
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "survey.db"

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "1234"

SURVEY = {
    "title": "학생 생활 만족도 설문",
    "description": "예시용 독립형 설문 웹앱입니다. 자유롭게 문항을 수정해서 사용하세요.",
    "questions": [
        {
            "id": "q1",
            "type": "radio",
            "text": "현재 학년은 어떻게 되나요?",
            "options": ["1학년", "2학년", "3학년", "4학년 이상"]
        },
        {
            "id": "q2",
            "type": "scale",
            "text": "현재 학교생활에 전반적으로 만족한다.",
            "scale_min": 1,
            "scale_max": 5,
            "scale_labels": {
                "1": "전혀 아니다",
                "5": "매우 그렇다"
            }
        },
        {
            "id": "q3",
            "type": "scale",
            "text": "수업과 과제의 양은 적절하다고 느낀다.",
            "scale_min": 1,
            "scale_max": 5,
            "scale_labels": {
                "1": "전혀 아니다",
                "5": "매우 그렇다"
            }
        },
        {
            "id": "q4",
            "type": "checkbox",
            "text": "평소 스트레스를 해소하는 방법을 모두 선택해주세요.",
            "options": ["운동", "게임", "수면", "친구 만나기", "음악 듣기", "기타"]
        },
        {
            "id": "q5",
            "type": "text",
            "text": "학교생활에서 가장 개선되었으면 하는 점을 자유롭게 적어주세요."
        }
    ]
}

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS responses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            submitted_at TEXT NOT NULL,
            q1 TEXT,
            q2 TEXT,
            q3 TEXT,
            q4 TEXT,
            q5 TEXT
        )
    """)
    conn.commit()
    conn.close()

def serialize_answer(question_id, form):
    values = form.getlist(question_id)
    if not values:
        return ""
    if len(values) == 1:
        return values[0]
    return ", ".join(values)

def login_required():
    return session.get("admin_logged_in", False)

@app.route("/")
def index():
    return render_template("survey.html", survey=SURVEY)

@app.route("/submit", methods=["POST"])
def submit():
    answers = {}
    for question in SURVEY["questions"]:
        answers[question["id"]] = serialize_answer(question["id"], request.form)

    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO responses (submitted_at, q1, q2, q3, q4, q5)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        answers["q1"],
        answers["q2"],
        answers["q3"],
        answers["q4"],
        answers["q5"],
    ))
    conn.commit()
    conn.close()

    return render_template("thanks.html", survey=SURVEY)

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session["admin_logged_in"] = True
            return redirect(url_for("admin_dashboard"))
        flash("아이디 또는 비밀번호가 올바르지 않습니다.")
    return render_template("login.html")

@app.route("/admin/logout")
def admin_logout():
    session.clear()
    return redirect(url_for("admin_login"))

@app.route("/admin")
def admin_dashboard():
    if not login_required():
        return redirect(url_for("admin_login"))

    conn = get_conn()
    rows = conn.execute("SELECT * FROM responses ORDER BY id DESC").fetchall()
    conn.close()

    total = len(rows)

    q1_counts = {}
    q4_counts = {}
    q2_values, q3_values = [], []

    for row in rows:
        if row["q1"]:
            q1_counts[row["q1"]] = q1_counts.get(row["q1"], 0) + 1
        if row["q2"]:
            try:
                q2_values.append(int(row["q2"]))
            except ValueError:
                pass
        if row["q3"]:
            try:
                q3_values.append(int(row["q3"]))
            except ValueError:
                pass
        if row["q4"]:
            for item in [x.strip() for x in row["q4"].split(",") if x.strip()]:
                q4_counts[item] = q4_counts.get(item, 0) + 1

    stats = {
        "total": total,
        "q1_counts": q1_counts,
        "q2_avg": round(sum(q2_values) / len(q2_values), 2) if q2_values else None,
        "q3_avg": round(sum(q3_values) / len(q3_values), 2) if q3_values else None,
        "q4_counts": q4_counts
    }

    return render_template("admin.html", rows=rows, stats=stats, survey=SURVEY)

@app.route("/admin/export")
def export_csv():
    if not login_required():
        return redirect(url_for("admin_login"))

    conn = get_conn()
    rows = conn.execute("SELECT * FROM responses ORDER BY id DESC").fetchall()
    conn.close()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["id", "submitted_at", "q1", "q2", "q3", "q4", "q5"])
    for row in rows:
        writer.writerow([row["id"], row["submitted_at"], row["q1"], row["q2"], row["q3"], row["q4"], row["q5"]])

    mem = io.BytesIO()
    mem.write(output.getvalue().encode("utf-8-sig"))
    mem.seek(0)
    return send_file(mem, mimetype="text/csv", as_attachment=True, download_name="survey_results.csv")

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
