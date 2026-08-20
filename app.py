from flask import Flask, render_template, request, jsonify
import sqlite3

app = Flask(__name__)

DATABASE = "management.db"


# ---------------- DATABASE ----------------

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def create_table():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            type TEXT NOT NULL,
            department TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# Create database/table when application starts
create_table()


# ---------------- HOME PAGE ----------------

@app.route("/")
def home():
    return render_template("index.html")


# ---------------- GET RECORDS ----------------

@app.route("/api/records", methods=["GET"])
def get_records():

    conn = get_db_connection()

    records = conn.execute(
        "SELECT * FROM records ORDER BY id"
    ).fetchall()

    conn.close()

    return jsonify([dict(record) for record in records])


# ---------------- ADD RECORD ----------------

@app.route("/api/records", methods=["POST"])
def add_record():

    data = request.get_json()

    name = data.get("name")
    email = data.get("email")
    phone = data.get("phone")
    record_type = data.get("type")
    department = data.get("department")

    if not all([
        name,
        email,
        phone,
        record_type,
        department
    ]):
        return jsonify({
            "error": "Please fill all fields."
        }), 400

    conn = get_db_connection()

    cursor = conn.execute("""
        INSERT INTO records
        (name, email, phone, type, department)
        VALUES (?, ?, ?, ?, ?)
    """, (
        name,
        email,
        phone,
        record_type,
        department
    ))

    conn.commit()

    new_id = cursor.lastrowid

    conn.close()

    return jsonify({
        "message": "Record added successfully",
        "id": new_id
    })


# ---------------- DELETE RECORD ----------------

@app.route("/api/records/<int:record_id>", methods=["DELETE"])
def delete_record(record_id):

    conn = get_db_connection()

    conn.execute(
        "DELETE FROM records WHERE id = ?",
        (record_id,)
    )

    conn.commit()
    conn.close()

    return jsonify({
        "message": "Record deleted successfully"
    })


# ---------------- RUN APPLICATION ----------------

if __name__ == "__main__":
    app.run(debug=True)