from flask import Flask, render_template, request, jsonify
import sqlite3

app = Flask(__name__)

DATABASE = "database.db"


# Database Connection
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# Database Creation
def create_database():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS fees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_name TEXT NOT NULL,
            student_class TEXT NOT NULL,
            total_fee REAL NOT NULL,
            paid_fee REAL NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# Website Home Page
@app.route("/")
def home():
    return render_template("fees.html")


# CREATE API - Save Fees
@app.route("/api/fees", methods=["POST"])
def add_fees():

    data = request.get_json(silent=True) or {}

    name = str(data.get("student_name", "")).strip()
    student_class = str(data.get("student_class", "")).strip()

    try:
        total = float(data.get("total_fee"))
        paid = float(data.get("paid_fee"))
    except (TypeError, ValueError):
        return jsonify({"error": "Invalid fees amount"}), 400

    if not name or not student_class:
        return jsonify({"error": "Student details required"}), 400

    if total <= 0 or paid < 0 or paid > total:
        return jsonify({"error": "Invalid payment amount"}), 400

    conn = get_db()

    conn.execute("""
        INSERT INTO fees
        (student_name, student_class, total_fee, paid_fee)
        VALUES (?, ?, ?, ?)
    """, (name, student_class, total, paid))

    conn.commit()
    conn.close()

    return jsonify({
        "message": "Fees saved successfully",
        "student_name": name,
        "pending_fee": total - paid
    }), 201


# READ API - Get Fees
@app.route("/api/fees", methods=["GET"])
def get_fees():

    conn = get_db()

    records = conn.execute(
        "SELECT * FROM fees ORDER BY id DESC"
    ).fetchall()

    conn.close()

    result = []

    for row in records:
        result.append({
            "id": row["id"],
            "student_name": row["student_name"],
            "student_class": row["student_class"],
            "total_fee": row["total_fee"],
            "paid_fee": row["paid_fee"],
            "pending_fee": row["total_fee"] - row["paid_fee"]
        })

    return jsonify(result)


# DASHBOARD API
@app.route("/api/dashboard", methods=["GET"])
def dashboard():

    conn = get_db()

    data = conn.execute("""
        SELECT
            COUNT(*) AS total_students,
            SUM(total_fee) AS total_fees,
            SUM(paid_fee) AS collected_fees,
            SUM(total_fee - paid_fee) AS pending_fees
        FROM fees
    """).fetchone()

    conn.close()

    return jsonify({
        "total_students": data["total_students"],
        "total_fees": data["total_fees"] or 0,
        "collected_fees": data["collected_fees"] or 0,
        "pending_fees": data["pending_fees"] or 0
    })


if __name__ == "__main__":
    create_database()
    app.run(debug=True)
