from flask import Flask, request, jsonify, g, render_template
from flask_cors import CORS
import sqlite3
import os
from datetime import datetime

DB_PATH = os.environ.get("DONOR_DB", "data/donors.db")
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

app = Flask(__name__, template_folder="templates")
CORS(app)

VALID_BLOOD_GROUPS = {"A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"}


def get_db():
    db = getattr(g, "_database", None)
    if db is None:
        db = g._database = sqlite3.connect(DB_PATH)
        db.row_factory = sqlite3.Row
    return db


def init_db():
    db = get_db()
    # city column is nullable now (no NOT NULL) so it can be omitted
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS donors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            blood_group TEXT NOT NULL,
            contact TEXT NOT NULL,
            city TEXT,
            notes TEXT,
            created_at TEXT NOT NULL
        )
        """
    )
    db.commit()


@app.before_request
def before_request():
    if not hasattr(g, "_db_initialized"):
        init_db()
        g._db_initialized = True


@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, "_database", None)
    if db is not None:
        db.close()


def validate_donor_payload(data):
    """
    Returns (errors_list, payload_dict)
    payload keys: name, blood_group, contact, city, notes
    """
    errors = []
    name = (data.get("name") or "").strip()
    blood = (data.get("blood_group") or data.get("blood") or "").strip().upper()
    contact = (data.get("contact") or "").strip()
    city = (data.get("city") or "").strip()  # optional
    notes = (data.get("notes") or "").strip()

    if not name:
        errors.append("name is required")
    if blood not in VALID_BLOOD_GROUPS:
        errors.append(f"blood_group must be one of {sorted(VALID_BLOOD_GROUPS)}")
    if not contact:
        errors.append("contact is required")

    payload = {
        "name": name,
        "blood_group": blood,
        "contact": contact,
        "city": city,
        "notes": notes,
    }
    return errors, payload


@app.route("/")
def home():
    return render_template("index.html", blood_groups=sorted(VALID_BLOOD_GROUPS))


@app.route("/search")
def search_page():
    return render_template("search.html")


@app.route("/about")
def about_page():
    return render_template("about.html")


@app.route("/donors", methods=["POST"])
def add_donor():
    # accept JSON or form data
    data = request.get_json(silent=True) or request.form.to_dict()
    errors, payload = validate_donor_payload(data)
    if errors:
        return jsonify({"success": False, "errors": errors}), 400

    # city may be empty string
    db = get_db()
    cur = db.execute(
        "INSERT INTO donors (name, blood_group, contact, city, notes, created_at) VALUES (?, ?, ?, ?, ?, ?)",
        (payload["name"], payload["blood_group"], payload["contact"], payload["city"], payload["notes"], datetime.utcnow().isoformat()),
    )
    db.commit()

    return jsonify({"success": True, "id": cur.lastrowid}), 201


@app.route("/donors", methods=["GET"])
def search_donors():
    # Query params: blood required, city optional, name optional
    blood = (request.args.get("blood") or "").strip().upper()
    city = (request.args.get("city") or "").strip().lower()
    name = (request.args.get("name") or "").strip().lower()
    limit = int(request.args.get("limit") or 100)

    if not blood:
        return jsonify({"success": False, "error": "please provide blood query param (e.g. /donors?blood=A+)"}), 400
    if blood not in VALID_BLOOD_GROUPS:
        return jsonify({"success": False, "error": f"invalid blood group. valid: {sorted(VALID_BLOOD_GROUPS)}"}), 400

    sql = "SELECT * FROM donors WHERE blood_group = ?"
    params = [blood]

    if city:
        sql += " AND LOWER(city) = ?"
        params.append(city)
    if name:
        sql += " AND LOWER(name) LIKE ?"
        params.append(f"%{name}%")

    sql += " ORDER BY created_at DESC LIMIT ?"
    params.append(limit)

    db = get_db()
    rows = db.execute(sql, params).fetchall()

    donors = [{
        "id": r["id"],
        "name": r["name"],
        "blood_group": r["blood_group"],
        "contact": r["contact"],
        "city": r["city"],
        "notes": r["notes"],
        "created_at": r["created_at"],
    } for r in rows]

    return jsonify({"success": True, "count": len(donors), "donors": donors})


if __name__ == "__main__":
    with app.app_context():
        init_db()
    app.run(host="0.0.0.0", port=5000)
