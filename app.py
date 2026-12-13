from flask import Flask, render_template, jsonify
from pathlib import Path
import sqlite3, random, time
import numpy as np
import joblib
from train_model import train_and_save

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "maintenance.db"
MODEL_PATH = BASE_DIR / "model.joblib"

app = Flask(__name__)

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS readings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
                temperature REAL NOT NULL,
                vibration REAL NOT NULL,
                pressure REAL NOT NULL,
                health_score REAL NOT NULL,
                failure_probability REAL NOT NULL,
                status TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
                severity TEXT NOT NULL,
                message TEXT NOT NULL,
                acknowledged INTEGER DEFAULT 0
            )
        """)

def get_model():
    if not MODEL_PATH.exists():
        train_and_save()
    return joblib.load(MODEL_PATH)

def generate_sensor_reading():
    # Simulated industrial sensor values; replace with a real sensor/MQTT source
    temperature = round(random.uniform(55, 102), 2)
    vibration = round(random.uniform(1.0, 8.0), 2)
    pressure = round(random.uniform(25, 65), 2)
    return temperature, vibration, pressure

def evaluate_reading(temperature, vibration, pressure):
    model = get_model()
    probability = float(model.predict_proba(
        np.array([[temperature, vibration, pressure]])
    )[0][1])
    # A transparent health indicator for the dashboard (0 = poor, 100 = healthy)
    risk_score = min(100, max(0, probability * 100))
    health = round(100 - risk_score, 1)
    if probability >= 0.70 or temperature >= 95 or vibration >= 7.0:
        status, severity = "Critical", "CRITICAL"
    elif probability >= 0.40 or temperature >= 85 or vibration >= 5.5:
        status, severity = "Warning", "WARNING"
    else:
        status, severity = "Healthy", None
    return round(probability * 100, 1), health, status, severity

@app.route("/")
def index():
    return render_template("dashboard.html")

@app.route("/api/reading")
def new_reading():
    temperature, vibration, pressure = generate_sensor_reading()
    probability, health, status, severity = evaluate_reading(
        temperature, vibration, pressure
    )
    with get_db() as conn:
        conn.execute("""
            INSERT INTO readings
            (temperature, vibration, pressure, health_score, failure_probability, status)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (temperature, vibration, pressure, health, probability, status))
        if severity:
            message = (
                f"{status} condition detected: temperature {temperature} °C, "
                f"vibration {vibration} mm/s, pressure {pressure} kPa. "
                f"Predicted failure risk: {probability}%."
            )
            # Avoid creating the same alert repeatedly on every refresh
            recent = conn.execute(
                "SELECT id FROM alerts WHERE message=? AND timestamp >= datetime('now','-2 minutes')",
                (message,)
            ).fetchone()
            if not recent:
                conn.execute("INSERT INTO alerts (severity, message) VALUES (?, ?)",
                             (severity, message))
    return jsonify({
        "temperature": temperature, "vibration": vibration, "pressure": pressure,
        "failure_probability": probability, "health_score": health, "status": status
    })

@app.route("/api/history")
def history():
    with get_db() as conn:
        rows = conn.execute("""
            SELECT timestamp, temperature, vibration, pressure, health_score,
                   failure_probability, status
            FROM readings ORDER BY id DESC LIMIT 20
        """).fetchall()
    return jsonify([dict(row) for row in reversed(rows)])

@app.route("/api/alerts")
def alerts():
    with get_db() as conn:
        rows = conn.execute("""
            SELECT id, timestamp, severity, message, acknowledged
            FROM alerts ORDER BY id DESC LIMIT 30
        """).fetchall()
    return jsonify([dict(row) for row in rows])

@app.route("/api/alerts/<int:alert_id>/acknowledge", methods=["POST"])
def acknowledge(alert_id):
    with get_db() as conn:
        conn.execute("UPDATE alerts SET acknowledged=1 WHERE id=?", (alert_id,))
    return jsonify({"success": True})

@app.route("/api/summary")
def summary():
    with get_db() as conn:
        total = conn.execute("SELECT COUNT(*) FROM readings").fetchone()[0]
        critical = conn.execute("SELECT COUNT(*) FROM readings WHERE status='Critical'").fetchone()[0]
        warning = conn.execute("SELECT COUNT(*) FROM readings WHERE status='Warning'").fetchone()[0]
        open_alerts = conn.execute("SELECT COUNT(*) FROM alerts WHERE acknowledged=0").fetchone()[0]
    return jsonify({"total_readings": total, "critical_readings": critical,
                    "warning_readings": warning, "open_alerts": open_alerts})

if __name__ == "__main__":
    init_db()
    if not MODEL_PATH.exists():
        train_and_save()
    print("Dashboard running at http://127.0.0.1:5000")
    app.run(debug=True, use_reloader=False)
