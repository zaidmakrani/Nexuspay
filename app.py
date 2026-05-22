from flask import Flask, jsonify, request, send_from_directory, session, redirect, url_for
from werkzeug.security import check_password_hash
from functools import wraps
import json, os
from datetime import datetime
from database import get_conn, init_db
from ml_models import (predict_attrition, predict_increment, detect_anomalies,
                        forecast_payroll, detect_overtime_abuse, dept_budget_analysis,
                        top_employees_of_month)

app = Flask(__name__, static_folder="static")
app.secret_key = "nexuspay-secret-2025-xK9#mP"

# ── AUTH DECORATOR ──
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            return jsonify({"error": "unauthorized"}), 401
        return f(*args, **kwargs)
    return decorated

# ── STATIC PAGES ──
@app.route("/")
def index():
    if "user_id" not in session:
        return send_from_directory("static", "login.html")
    return send_from_directory("static", "index.html")

@app.route("/app")
def main_app():
    if "user_id" not in session:
        return redirect("/")
    return send_from_directory("static", "index.html")

# ── AUTH ROUTES ──
@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json()
    username = data.get("username","").strip()
    password = data.get("password","")
    conn = get_conn()
    user = conn.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
    if user and check_password_hash(user["password_hash"], password):
        conn.execute("UPDATE users SET last_login=? WHERE id=?",
                     (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), user["id"]))
        conn.commit()
        conn.close()
        session["user_id"]   = user["id"]
        session["username"]  = user["username"]
        session["full_name"] = user["full_name"]
        session["role"]      = user["role"]
        return jsonify({"success": True, "user": {"username": user["username"], "full_name": user["full_name"], "role": user["role"]}})
    conn.close()
    return jsonify({"success": False, "message": "Invalid username or password"}), 401

@app.route("/api/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"success": True})

@app.route("/api/me")
def me():
    if "user_id" not in session:
        return jsonify({"logged_in": False}), 401
    return jsonify({"logged_in": True, "username": session["username"],
                    "full_name": session["full_name"], "role": session["role"]})

# ── DASHBOARD ──
@app.route("/api/dashboard")
@login_required
def dashboard():
    conn = get_conn()
    emp_count    = conn.execute("SELECT COUNT(*) FROM employees WHERE status='Active'").fetchone()[0]
    total_payroll= conn.execute("SELECT SUM(net_pay) FROM payroll WHERE month=(SELECT MAX(month) FROM payroll)").fetchone()[0]
    avg_perf     = conn.execute("SELECT AVG(performance_score) FROM performance WHERE year=2024").fetchone()[0]
    pending      = conn.execute("SELECT COUNT(*) FROM payroll WHERE status='Processed'").fetchone()[0]
    conn.close()
    return jsonify({
        "total_employees":  emp_count,
        "monthly_payroll":  round(total_payroll or 0, 0),
        "avg_performance":  round(avg_perf or 0, 1),
        "payrolls_processed": pending
    })

# ── EMPLOYEES ──
@app.route("/api/employees")
@login_required
def get_employees():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM employees ORDER BY department").fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])

@app.route("/api/employee/<emp_id>")
@login_required
def get_employee(emp_id):
    conn = get_conn()
    emp     = dict(conn.execute("SELECT * FROM employees WHERE emp_id=?", (emp_id,)).fetchone())
    payslips= conn.execute("SELECT * FROM payroll WHERE emp_id=? ORDER BY month DESC LIMIT 6", (emp_id,)).fetchall()
    att     = conn.execute("SELECT * FROM attendance WHERE emp_id=? ORDER BY month DESC LIMIT 6", (emp_id,)).fetchall()
    perf    = conn.execute("SELECT * FROM performance WHERE emp_id=? ORDER BY year DESC,quarter DESC LIMIT 8", (emp_id,)).fetchall()
    conn.close()
    return jsonify({"employee": emp, "payslips": [dict(r) for r in payslips],
                    "attendance": [dict(r) for r in att], "performance": [dict(r) for r in perf]})

# ── PAYROLL ──
@app.route("/api/payroll")
@login_required
def get_payroll():
    conn  = get_conn()
    month = request.args.get("month","")
    q     = "SELECT p.*,e.name,e.department,e.designation FROM payroll p JOIN employees e ON p.emp_id=e.emp_id WHERE p.month=? ORDER BY e.department"
    if not month:
        month = conn.execute("SELECT MAX(month) FROM payroll").fetchone()[0]
    rows = conn.execute(q, (month,)).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])

@app.route("/api/months")
@login_required
def get_months():
    conn = get_conn()
    rows = conn.execute("SELECT DISTINCT month FROM payroll ORDER BY month DESC").fetchall()
    conn.close()
    return jsonify([r["month"] for r in rows])

# ── ML PREDICTIONS ──
@app.route("/api/predict/attrition")
@login_required
def api_attrition():
    emp_id = request.args.get("emp_id")
    return jsonify(predict_attrition(emp_id))

@app.route("/api/predict/increment")
@login_required
def api_increment():
    emp_id = request.args.get("emp_id")
    return jsonify(predict_increment(emp_id))

@app.route("/api/predict/anomaly")
@login_required
def api_anomaly():
    return jsonify(detect_anomalies())

@app.route("/api/predict/forecast")
@login_required
def api_forecast():
    return jsonify(forecast_payroll())

@app.route("/api/predict/overtime")
@login_required
def api_overtime():
    return jsonify(detect_overtime_abuse())

@app.route("/api/dept/budget")
@login_required
def api_budget():
    return jsonify(dept_budget_analysis())

@app.route("/api/predict/top-employees")
@login_required
def api_top_employees():
    month = request.args.get("month")
    return jsonify(top_employees_of_month(month))

if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)
