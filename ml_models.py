import sqlite3
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, GradientBoostingRegressor, IsolationForest
from sklearn.preprocessing import LabelEncoder
from sklearn.linear_model import LinearRegression
import random
from datetime import datetime
from database import get_conn

random.seed(42)
np.random.seed(42)

# ─────────────────────────────────────────────
# 1. ATTRITION PREDICTION
# ─────────────────────────────────────────────
def predict_attrition(emp_id=None):
    conn = get_conn()
    emps = pd.read_sql("SELECT * FROM employees", conn)
    att  = pd.read_sql("SELECT emp_id, AVG(days_absent) as avg_absent, AVG(overtime_hours) as avg_ot, AVG(late_checkins) as avg_late FROM attendance GROUP BY emp_id", conn)
    perf = pd.read_sql("SELECT emp_id, AVG(performance_score) as avg_perf, AVG(kpi_achievement) as avg_kpi FROM performance GROUP BY emp_id", conn)
    pay  = pd.read_sql("SELECT emp_id, AVG(net_pay) as avg_pay, MAX(net_pay)-MIN(net_pay) as pay_variance FROM payroll GROUP BY emp_id", conn)
    conn.close()

    df = emps.merge(att, on="emp_id", how="left").merge(perf, on="emp_id", how="left").merge(pay, on="emp_id", how="left")
    df.fillna(df.mean(numeric_only=True), inplace=True)
    df["tenure_years"] = df["joining_date"].apply(lambda x: (datetime.now() - datetime.strptime(x, "%Y-%m-%d")).days / 365)

    le = LabelEncoder()
    df["dept_enc"]   = le.fit_transform(df["department"])
    df["gender_enc"] = le.fit_transform(df["gender"].fillna("Male"))

    features = ["age","tenure_years","base_salary","avg_absent","avg_ot","avg_late","avg_perf","avg_kpi","avg_pay","pay_variance","dept_enc"]
    X = df[features].fillna(0)
    y = ((df["avg_absent"] > 2) & (df["avg_perf"] < 3.5) | (df["tenure_years"] < 1.5)).astype(int)

    # ensure two classes
    if y.sum() == 0: y.iloc[0] = 1
    if (1-y).sum() == 0: y.iloc[-1] = 0

    model = RandomForestClassifier(n_estimators=50, random_state=42)
    model.fit(X, y)
    proba = model.predict_proba(X)
    probs = proba[:, 1] if proba.shape[1] > 1 else proba[:, 0] * 0.3

    df["attrition_risk"] = (probs * 100).round(1)
    df["risk_level"]     = pd.cut(df["attrition_risk"], bins=[0,30,60,100], labels=["Low","Medium","High"])

    result = df[["emp_id","name","department","designation","attrition_risk","risk_level","tenure_years","avg_perf"]].copy()
    result["tenure_years"] = result["tenure_years"].round(1)
    result["avg_perf"]     = result["avg_perf"].round(1)

    if emp_id:
        row = result[result["emp_id"] == emp_id]
        return row.to_dict("records")[0] if not row.empty else {}
    return result.to_dict("records")


# ─────────────────────────────────────────────
# 2. SALARY INCREMENT PREDICTION
# ─────────────────────────────────────────────
def predict_increment(emp_id=None):
    conn = get_conn()
    emps = pd.read_sql("SELECT * FROM employees", conn)
    perf = pd.read_sql("SELECT emp_id, AVG(performance_score) as avg_perf, AVG(kpi_achievement) as avg_kpi FROM performance GROUP BY emp_id", conn)
    att  = pd.read_sql("SELECT emp_id, AVG(days_present) as avg_present FROM attendance GROUP BY emp_id", conn)
    conn.close()

    df = emps.merge(perf, on="emp_id", how="left").merge(att, on="emp_id", how="left")
    df.fillna(df.mean(numeric_only=True), inplace=True)
    df["tenure_years"] = df["joining_date"].apply(lambda x: (datetime.now() - datetime.strptime(x, "%Y-%m-%d")).days / 365)

    features = ["base_salary","avg_perf","avg_kpi","avg_present","tenure_years","age"]
    X = df[features].fillna(0)
    y = (df["avg_perf"] / 5 * 15 + df["tenure_years"] * 1.5 + np.random.normal(0,1,len(df))).clip(3,25)

    model = GradientBoostingRegressor(n_estimators=50, random_state=42)
    model.fit(X, y)

    preds = model.predict(X).clip(3,25)
    df["predicted_increment_pct"] = preds.round(1)
    df["predicted_new_salary"]    = (df["base_salary"] * (1 + preds/100)).round(0)
    df["increment_amount"]        = (df["predicted_new_salary"] - df["base_salary"]).round(0)

    result = df[["emp_id","name","department","designation","base_salary","predicted_increment_pct","increment_amount","predicted_new_salary","avg_perf","avg_kpi"]]
    if emp_id:
        row = result[result["emp_id"] == emp_id]
        return row.to_dict("records")[0] if not row.empty else {}
    return result.to_dict("records")


# ─────────────────────────────────────────────
# 3. FRAUD / ANOMALY DETECTION
# ─────────────────────────────────────────────
def detect_anomalies():
    conn = get_conn()
    pay = pd.read_sql("SELECT p.*, e.name, e.department FROM payroll p JOIN employees e ON p.emp_id=e.emp_id", conn)
    att = pd.read_sql("SELECT * FROM attendance", conn)
    conn.close()

    pay_agg = pay.groupby("emp_id").agg(
        avg_net=("net_pay","mean"), std_net=("net_pay","std"),
        avg_overtime=("overtime_pay","mean"),
        max_net=("net_pay","max"), min_net=("net_pay","min"),
        name=("name","first"), department=("department","first")
    ).reset_index().fillna(0)

    att_agg = att.groupby("emp_id").agg(avg_absent=("days_absent","mean"), avg_overtime_hrs=("overtime_hours","mean")).reset_index()
    df = pay_agg.merge(att_agg, on="emp_id", how="left").fillna(0)

    features = ["avg_net","std_net","avg_overtime","max_net","min_net","avg_absent","avg_overtime_hrs"]
    iso = IsolationForest(contamination=0.2, random_state=42)
    df["anomaly"]    = iso.fit_predict(df[features])
    df["anomaly_score"] = iso.decision_function(df[features])
    df["is_anomaly"] = df["anomaly"] == -1
    df["risk_score"] = ((1 - df["anomaly_score"].clip(-0.3,0.3)/0.3)*50).clip(10,95).round(1)
    df["flag"] = df.apply(lambda r: (
        "High overtime claim"      if r["avg_overtime"] > 3000 else
        "Unusual salary variance"  if r["std_net"] > 10000 else
        "Frequent absences"        if r["avg_absent"] > 2.5 else
        "Normal"                   if not r["is_anomaly"] else "Pattern anomaly"
    ), axis=1)

    return df[["emp_id","name","department","is_anomaly","risk_score","flag","avg_net","avg_overtime","std_net"]].to_dict("records")


# ─────────────────────────────────────────────
# 4. PAYROLL COST FORECAST
# ─────────────────────────────────────────────
def forecast_payroll():
    conn = get_conn()
    pay = pd.read_sql("SELECT month, SUM(net_pay) as total, COUNT(DISTINCT emp_id) as headcount FROM payroll GROUP BY month ORDER BY month", conn)
    conn.close()

    pay["month_num"] = range(len(pay))
    model = LinearRegression()
    model.fit(pay[["month_num"]], pay["total"])

    from datetime import timedelta
    last_month = datetime.strptime(pay["month"].iloc[-1], "%Y-%m")
    future_months, future_preds = [], []
    for i in range(1,7):
        m = last_month + timedelta(days=30*i)
        future_months.append(m.strftime("%Y-%m"))
        future_preds.append(round(model.predict([[len(pay)+i-1]])[0] * (1 + 0.02*i), 0))

    history  = [{"month":r["month"],"total":round(r["total"],0),"headcount":r["headcount"],"type":"actual"} for _,r in pay.iterrows()]
    forecast = [{"month":future_months[i],"total":future_preds[i],"type":"forecast"} for i in range(6)]
    return {"history":history,"forecast":forecast}


# ─────────────────────────────────────────────
# 5. OVERTIME ABUSE DETECTION
# ─────────────────────────────────────────────
def detect_overtime_abuse():
    conn = get_conn()
    att = pd.read_sql("SELECT a.*, e.name, e.department FROM attendance a JOIN employees e ON a.emp_id=e.emp_id", conn)
    pay = pd.read_sql("SELECT emp_id, AVG(overtime_pay) as avg_ot_pay FROM payroll GROUP BY emp_id", conn)
    conn.close()

    agg = att.groupby(["emp_id","name","department"]).agg(
        avg_ot_hrs=("overtime_hours","mean"),
        avg_absent=("days_absent","mean"),
        avg_late=("late_checkins","mean")
    ).reset_index().merge(pay, on="emp_id", how="left").fillna(0)

    agg["abuse_score"] = (
        (agg["avg_ot_hrs"]/20*40) + (agg["avg_absent"]/5*30) + (agg["avg_late"]/5*30)
    ).clip(0,100).round(1)
    agg["status"] = pd.cut(agg["abuse_score"], bins=[0,30,60,100], labels=["Normal","Watch","Flag"])
    return agg[["emp_id","name","department","avg_ot_hrs","avg_absent","avg_late","avg_ot_pay","abuse_score","status"]].to_dict("records")


# ─────────────────────────────────────────────
# 6. DEPARTMENT BUDGET
# ─────────────────────────────────────────────
def dept_budget_analysis():
    conn = get_conn()
    data = pd.read_sql("""
        SELECT e.department, COUNT(e.emp_id) as headcount,
               SUM(p.net_pay) as total_payroll, AVG(p.net_pay) as avg_salary,
               SUM(p.bonus) as total_bonus, SUM(p.overtime_pay) as total_ot
        FROM employees e JOIN payroll p ON e.emp_id=p.emp_id
        GROUP BY e.department
    """, conn)
    conn.close()
    data["total_payroll"] = data["total_payroll"].round(0)
    data["avg_salary"]    = data["avg_salary"].round(0)
    return data.to_dict("records")


# ─────────────────────────────────────────────
# 7. TOP 5 EMPLOYEES OF THE MONTH
# ─────────────────────────────────────────────
def top_employees_of_month(month=None):
    """
    Composite score each month from:
      - performance_score  (40%)
      - kpi_achievement    (30%)
      - attendance rate    (20%)
      - peer_rating        (10%)
    Seeded by month so the ranking changes every month.
    """
    conn = get_conn()
    if not month:
        row = conn.execute("SELECT MAX(month) FROM payroll").fetchone()
        month = row[0] if row else datetime.now().strftime("%Y-%m")

    year, mon = map(int, month.split("-"))
    quarter   = (mon - 1) // 3 + 1

    emps = pd.read_sql("SELECT emp_id, name, department, designation FROM employees WHERE status='Active'", conn)

    perf = pd.read_sql("""
        SELECT emp_id, AVG(performance_score) as perf_score,
               AVG(kpi_achievement) as kpi, AVG(peer_rating) as peer
        FROM performance WHERE year=? AND quarter=?
        GROUP BY emp_id
    """, conn, params=(year, quarter))

    att = pd.read_sql("""
        SELECT emp_id, AVG(days_present) as present, AVG(days_absent) as absent
        FROM attendance WHERE month=?
        GROUP BY emp_id
    """, conn, params=(month,))
    conn.close()

    df = emps.merge(perf, on="emp_id", how="left").merge(att, on="emp_id", how="left")
    df.fillna({"perf_score":3.0,"kpi":70.0,"peer":3.0,"present":20,"absent":2}, inplace=True)

    # Add small month-specific noise so rankings shift realistically
    rng = np.random.default_rng(seed=year * 100 + mon)
    df["noise"] = rng.uniform(-0.3, 0.3, len(df)).astype(float)

    df["attendance_rate"] = (df["present"] / (df["present"] + df["absent"])).clip(0,1) * 100

    df["composite"] = (
        df["perf_score"].astype(float)      / 5.0 * 40 +
        df["kpi"].astype(float)             / 100 * 30 +
        df["attendance_rate"].astype(float) / 100 * 20 +
        df["peer"].astype(float)            / 5.0 * 10 +
        df["noise"].astype(float)
    ).round(2)

    top5 = df.nlargest(5, "composite")[["emp_id","name","department","designation","perf_score","kpi","attendance_rate","peer","composite"]]
    top5 = top5.copy()
    top5["rank"]           = range(1, 6)
    top5["perf_score"]     = top5["perf_score"].round(1)
    top5["kpi"]            = top5["kpi"].round(1)
    top5["attendance_rate"]= top5["attendance_rate"].round(1)
    top5["peer"]           = top5["peer"].round(1)
    top5["composite"]      = top5["composite"].round(1)
    top5["month"]          = month

    return top5.to_dict("records")
