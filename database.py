import sqlite3
import json
from datetime import datetime, timedelta
import random

DB_PATH = "nexuspay.db"

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_conn()
    c = conn.cursor()

    c.executescript("""
    CREATE TABLE IF NOT EXISTS employees (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        emp_id TEXT UNIQUE NOT NULL,
        name TEXT NOT NULL,
        department TEXT NOT NULL,
        designation TEXT NOT NULL,
        base_salary REAL NOT NULL,
        joining_date TEXT NOT NULL,
        age INTEGER,
        gender TEXT,
        email TEXT,
        phone TEXT,
        location TEXT,
        manager TEXT,
        employment_type TEXT DEFAULT 'Full-time',
        status TEXT DEFAULT 'Active'
    );

    CREATE TABLE IF NOT EXISTS payroll (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        emp_id TEXT NOT NULL,
        month TEXT NOT NULL,
        base_salary REAL,
        hra REAL,
        da REAL,
        special_allowance REAL,
        pf_deduction REAL,
        tax_deduction REAL,
        other_deductions REAL,
        overtime_pay REAL,
        bonus REAL,
        gross_pay REAL,
        net_pay REAL,
        status TEXT DEFAULT 'Processed',
        processed_date TEXT
    );

    CREATE TABLE IF NOT EXISTS attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        emp_id TEXT NOT NULL,
        month TEXT NOT NULL,
        days_present INTEGER,
        days_absent INTEGER,
        leaves_taken INTEGER,
        overtime_hours REAL,
        late_checkins INTEGER
    );

    CREATE TABLE IF NOT EXISTS performance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        emp_id TEXT NOT NULL,
        year INTEGER,
        quarter INTEGER,
        performance_score REAL,
        kpi_achievement REAL,
        manager_rating REAL,
        peer_rating REAL,
        goals_completed INTEGER,
        total_goals INTEGER
    );

    CREATE TABLE IF NOT EXISTS predictions_log (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        prediction_type TEXT,
        emp_id TEXT,
        result TEXT,
        confidence REAL,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        full_name TEXT,
        role TEXT DEFAULT 'hr',
        email TEXT,
        last_login TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # Seed default users
    from werkzeug.security import generate_password_hash
    default_users = [
        ("admin",    generate_password_hash("admin123"),    "Admin User",     "admin", "admin@nexuspay.in"),
        ("hr_head",  generate_password_hash("hr1234"),      "Sneha Gupta",    "hr",    "sneha.gupta@nexuspay.in"),
        ("finance",  generate_password_hash("fin1234"),     "Anjali Desai",   "finance","anjali.desai@nexuspay.in"),
    ]
    for u in default_users:
        c.execute("INSERT OR IGNORE INTO users (username,password_hash,full_name,role,email) VALUES (?,?,?,?,?)", u)

    # Seed employees
    employees = [
        ("EMP001", "Aarav Sharma",    "Engineering", "Senior Software Engineer", 95000,  "2020-03-15", 29, "Male",   "aarav.sharma@nexuspay.in",    "9876543210", "Mumbai",    "Rajesh Kumar", "Full-time"),
        ("EMP002", "Priya Patel",     "Engineering", "Tech Lead",                130000, "2019-06-01", 32, "Female", "priya.patel@nexuspay.in",     "9876543211", "Bangalore", "Rajesh Kumar", "Full-time"),
        ("EMP003", "Rahul Mehta",     "Sales",       "Sales Manager",            85000,  "2021-01-10", 34, "Male",   "rahul.mehta@nexuspay.in",     "9876543212", "Delhi",     "Anita Singh",  "Full-time"),
        ("EMP004", "Sneha Gupta",     "HR",          "HR Business Partner",      72000,  "2020-09-20", 28, "Female", "sneha.gupta@nexuspay.in",     "9876543213", "Pune",      "Meera Joshi",  "Full-time"),
        ("EMP005", "Arjun Nair",      "Finance",     "Finance Analyst",          78000,  "2022-02-14", 26, "Male",   "arjun.nair@nexuspay.in",      "9876543214", "Hyderabad", "Vikram Rao",   "Full-time"),
        ("EMP006", "Kavya Reddy",     "Engineering", "Junior Developer",         55000,  "2023-07-01", 23, "Female", "kavya.reddy@nexuspay.in",     "9876543215", "Bangalore", "Priya Patel",  "Full-time"),
        ("EMP007", "Vikram Singh",    "Marketing",   "Marketing Manager",        88000,  "2019-11-05", 36, "Male",   "vikram.singh@nexuspay.in",    "9876543216", "Mumbai",    "CEO",          "Full-time"),
        ("EMP008", "Anjali Desai",    "Finance",     "CFO",                      210000, "2018-04-01", 42, "Female", "anjali.desai@nexuspay.in",    "9876543217", "Mumbai",    "CEO",          "Full-time"),
        ("EMP009", "Rohan Joshi",     "Sales",       "Sales Executive",          48000,  "2023-01-15", 24, "Male",   "rohan.joshi@nexuspay.in",     "9876543218", "Delhi",     "Rahul Mehta",  "Full-time"),
        ("EMP010", "Deepa Krishnan",  "Engineering", "DevOps Engineer",          105000, "2020-08-10", 30, "Female", "deepa.krishnan@nexuspay.in",  "9876543219", "Chennai",   "Rajesh Kumar", "Full-time"),
        ("EMP011", "Manish Agarwal",  "Operations",  "Operations Head",          115000, "2017-06-20", 38, "Male",   "manish.agarwal@nexuspay.in",  "9876543220", "Pune",      "CEO",          "Full-time"),
        ("EMP012", "Shreya Bansal",   "HR",          "Talent Acquisition",       62000,  "2022-05-01", 27, "Female", "shreya.bansal@nexuspay.in",   "9876543221", "Gurgaon",   "Sneha Gupta",  "Full-time"),
    ]

    c.executemany("""INSERT OR IGNORE INTO employees
        (emp_id,name,department,designation,base_salary,joining_date,age,gender,email,phone,location,manager,employment_type)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""", employees)

    # Seed payroll for last 6 months
    months = []
    d = datetime.now()
    for i in range(6):
        months.append((d - timedelta(days=30*i)).strftime("%Y-%m"))
    months.reverse()

    random.seed(42)
    for emp in employees:
        emp_id, _, _, _, base, *_ = emp
        for month in months:
            hra      = base * 0.20
            da       = base * 0.10
            special  = base * 0.15
            gross    = base + hra + da + special
            pf       = base * 0.12
            tax      = gross * 0.10 if gross > 50000 else gross * 0.05
            overtime = random.uniform(0, 5000)
            bonus    = base * 0.10 if month.endswith("12") or month.endswith("03") else 0
            net      = gross + overtime + bonus - pf - tax
            c.execute("""INSERT OR IGNORE INTO payroll
                (emp_id,month,base_salary,hra,da,special_allowance,pf_deduction,tax_deduction,
                other_deductions,overtime_pay,bonus,gross_pay,net_pay,processed_date)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (emp_id, month, base, hra, da, special, pf, tax, 0, round(overtime,2),
                 round(bonus,2), round(gross,2), round(net,2), month+"-28"))

    # Seed attendance
    for emp in employees:
        emp_id = emp[0]
        for month in months:
            c.execute("""INSERT OR IGNORE INTO attendance
                (emp_id,month,days_present,days_absent,leaves_taken,overtime_hours,late_checkins)
                VALUES (?,?,?,?,?,?,?)""",
                (emp_id, month,
                 random.randint(18,23), random.randint(0,3), random.randint(0,2),
                 round(random.uniform(0,20),1), random.randint(0,5)))

    # Seed performance — vary scores month-by-month so "Employee of Month" changes
    random.seed(7)
    for emp in employees:
        emp_id = emp[0]
        for year in [2023, 2024, 2025]:
            for q in [1,2,3,4]:
                goals     = random.randint(4,8)
                completed = random.randint(int(goals*0.6), goals)
                c.execute("""INSERT OR IGNORE INTO performance
                    (emp_id,year,quarter,performance_score,kpi_achievement,manager_rating,peer_rating,goals_completed,total_goals)
                    VALUES (?,?,?,?,?,?,?,?,?)""",
                    (emp_id, year, q,
                     round(random.uniform(2.5,5.0),1),
                     round(random.uniform(60,100),1),
                     round(random.uniform(2.5,5.0),1),
                     round(random.uniform(2.5,5.0),1),
                     completed, goals))

    conn.commit()
    conn.close()
    print("Database initialized successfully!")

if __name__ == "__main__":
    init_db()
