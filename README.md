# NexusPay — AI Payroll Intelligence System

```
███╗   ██╗███████╗██╗  ██╗██╗   ██╗███████╗██████╗  █████╗ ██╗   ██╗
████╗  ██║██╔════╝╚██╗██╔╝██║   ██║██╔════╝██╔══██╗██╔══██╗╚██╗ ██╔╝
██╔██╗ ██║█████╗   ╚███╔╝ ██║   ██║███████╗██████╔╝███████║ ╚████╔╝ 
██║╚██╗██║██╔══╝   ██╔██╗ ██║   ██║╚════██║██╔═══╝ ██╔══██║  ╚██╔╝  
██║ ╚████║███████╗██╔╝ ██╗╚██████╔╝███████║██║     ██║  ██║   ██║   
╚═╝  ╚═══╝╚══════╝╚═╝  ╚═╝ ╚═════╝ ╚══════╝╚═╝     ╚═╝  ╚═╝   ╚═╝   
```

> Full-stack AI/ML Payroll Intelligence Platform with 6 prediction models

---

## 🚀 Quick Start

### Step 1 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 2 — Run the app
```bash
python app.py
```

### Step 3 — Open in browser
```
http://localhost:5000
```

That's it! Database auto-creates with 12 seeded employees and 6 months of data.

---

## 🧠 AI/ML Models

| Feature | Algorithm | Input Data | Output |
|---|---|---|---|
| **Attrition Risk** | Random Forest Classifier | Attendance, performance, salary, tenure | Risk score 0–100% |
| **Salary Increment** | Gradient Boosting Regressor | KPI, performance score, tenure, market data | Recommended increment % |
| **Fraud Detection** | Isolation Forest | Payroll patterns, overtime, salary variance | Anomaly flag + risk score |
| **Cost Forecast** | Linear Regression + trend | 6-month payroll history | Next 6 months projection |
| **Overtime Abuse** | Rule-based Clustering | Overtime hours, absences, late check-ins | Abuse score + status |
| **Dept Budget** | Aggregation + Visualization | All payroll records | Department-wise breakdown |

---

## 📁 Project Structure

```
nexuspay/
│
├── app.py              ← Flask REST API (all routes)
├── database.py         ← SQLite setup + seed data (12 employees)
├── ml_models.py        ← All 6 AI/ML prediction models
├── requirements.txt    ← Python dependencies
├── nexuspay.db         ← SQLite database (auto-generated)
│
└── static/
    └── index.html      ← Full frontend SPA (HTML + CSS + JS)
```

---

## 🗃️ Database Schema

### `employees` table
- emp_id, name, department, designation, base_salary
- joining_date, age, gender, email, phone, location, manager

### `payroll` table
- base_salary, hra, da, special_allowance
- pf_deduction, tax_deduction, overtime_pay, bonus
- gross_pay, net_pay, month, status

### `attendance` table
- days_present, days_absent, leaves_taken
- overtime_hours, late_checkins, month

### `performance` table
- performance_score, kpi_achievement
- manager_rating, peer_rating
- goals_completed, total_goals, year, quarter

---

## 🌐 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/dashboard` | KPI summary stats |
| GET | `/api/employees` | All employees list |
| GET | `/api/employee/<emp_id>` | Employee + payslips + performance |
| GET | `/api/payroll?month=YYYY-MM` | Payroll register by month |
| GET | `/api/months` | Available payroll months |
| GET | `/api/predict/attrition` | Attrition risk scores (ML) |
| GET | `/api/predict/increment` | Increment recommendations (ML) |
| GET | `/api/predict/anomaly` | Fraud/anomaly flags (ML) |
| GET | `/api/predict/forecast` | 6-month cost forecast (ML) |
| GET | `/api/predict/overtime` | Overtime abuse scores (ML) |
| GET | `/api/dept/budget` | Department budget analysis |

---

## 👥 Pre-seeded Employees

| EMP ID | Name | Department | Role | Salary |
|---|---|---|---|---|
| EMP001 | Aarav Sharma | Engineering | Senior SWE | ₹95,000 |
| EMP002 | Priya Patel | Engineering | Tech Lead | ₹1,30,000 |
| EMP003 | Rahul Mehta | Sales | Sales Manager | ₹85,000 |
| EMP004 | Sneha Gupta | HR | HR Business Partner | ₹72,000 |
| EMP005 | Arjun Nair | Finance | Finance Analyst | ₹78,000 |
| EMP006 | Kavya Reddy | Engineering | Junior Developer | ₹55,000 |
| EMP007 | Vikram Singh | Marketing | Marketing Manager | ₹88,000 |
| EMP008 | Anjali Desai | Finance | CFO | ₹2,10,000 |
| EMP009 | Rohan Joshi | Sales | Sales Executive | ₹48,000 |
| EMP010 | Deepa Krishnan | Engineering | DevOps Engineer | ₹1,05,000 |
| EMP011 | Manish Agarwal | Operations | Operations Head | ₹1,15,000 |
| EMP012 | Shreya Bansal | HR | Talent Acquisition | ₹62,000 |

---

## 🎨 UI Features

- **Warm parchment theme** — not fully white, easy on eyes
- **Smooth page transitions** — fade + slide animations
- **Staggered card animations** — on page load
- **Interactive side panel** — click any employee for full details + AI scores
- **Live charts** — Chart.js with custom styling
- **Progress bars** — animated risk indicators
- **Responsive tables** — sortable, filterable
- **Toast notifications** — for user feedback
- **Search** — global employee search in topbar

---

## 🔧 Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python + Flask |
| Database | SQLite (via Python sqlite3) |
| ML Models | scikit-learn, pandas, numpy |
| Frontend | Vanilla HTML/CSS/JS (no framework) |
| Charts | Chart.js 4.4 |
| Fonts | Sora + DM Mono (Google Fonts) |

---

## 📈 Extending the Project

### Add more employees
Edit `database.py` → `employees` list → re-run `python database.py`

### Retrain models on real data
Replace synthetic labels in `ml_models.py` with real historical data

### Add authentication
Use Flask-Login + bcrypt for user sessions

### Deploy to cloud
Works on Render, Railway, Heroku with minor config changes
(swap SQLite → PostgreSQL for production)

---

## 🏢 Real-world Companies Using Similar Systems

- **Darwinbox** — AI-powered HR & payroll (India)
- **Keka HR** — Predictive HR analytics
- **Workday** — ML-based workforce planning
- **ADP** — Payroll anomaly detection
- **Rippling** — Automated payroll + HR intelligence

---

*Built with ❤️ using Python, scikit-learn, Flask & vanilla JS*
*NexusPay — Where AI meets Payroll Intelligence*
