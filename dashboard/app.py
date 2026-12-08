
from flask import Flask, jsonify, render_template
import sqlite3
import subprocess
from pathlib import Path

app = Flask(__name__)

DB_PATH = Path("/var/lib/autohealops/incidents.db")


def get_database():
    # Read-only connection: dashboard cannot modify incidents.
    return sqlite3.connect(
        f"file:{DB_PATH}?mode=ro",
        uri=True
    )


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/stats")
def stats():
    with get_database() as conn:
        row = conn.execute("""
            SELECT
                COUNT(*),
                SUM(CASE WHEN status = 'SUCCESS' THEN 1 ELSE 0 END),
                AVG(CASE WHEN status = 'SUCCESS'
                    THEN duration_seconds END)
            FROM incidents
        """).fetchone()

    total = row[0]
    successful = row[1] or 0
    average = row[2]

    return jsonify({
        "total_incidents": total,
        "successful_recoveries": successful,
        "failed_recoveries": total - successful,
        "success_rate": round(successful / total * 100, 2)
            if total else 0,
        "average_recovery_duration_seconds": round(average, 2)
            if average is not None else None
    })


@app.route("/api/incidents")
def incidents():
    with get_database() as conn:
        conn.row_factory = sqlite3.Row

        rows = conn.execute("""
            SELECT id, service, status, duration_seconds
            FROM incidents
            ORDER BY id DESC
            LIMIT 10
        """).fetchall()

    return jsonify([dict(row) for row in rows])



@app.route("/api/status")
def status():
    def service_is_active(unit):
        try:
            result = subprocess.run(
                ["/usr/bin/systemctl", "is-active", "--quiet", unit],
                timeout=3,
                check=False
            )
            return result.returncode == 0
        except subprocess.TimeoutExpired:
            return False

    return jsonify({
        "nginx": "active" if service_is_active("nginx") else "inactive",
        "puppet_timer": (
            "active"
            if service_is_active("autohealops-puppet.timer")
            else "inactive"
        )
    })

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)

