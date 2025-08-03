import sqlite3
from flask import Flask, request, jsonify, g, render_template
from flask_cors import CORS

# === Flask Setup ===
app = Flask(__name__)
CORS(app)

# === SQLite Setup ===
DATABASE = "scores.db"

def get_db():
    db = getattr(g, "_database", None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, "_database", None)
    if db is not None:
        db.close()

def init_db():
    with app.app_context():
        db = get_db()
        db.execute("""
            CREATE TABLE IF NOT EXISTS scores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                score INTEGER NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        db.commit()

# === Routes ===

@app.route("/")
def index():
    db = get_db()
    cur = db.execute("SELECT username, score, timestamp FROM scores ORDER BY score DESC LIMIT 10")
    rows = cur.fetchall()
    return render_template("leaderboard.html", scores=rows)
@app.route("/submit_score", methods=["POST"])
def submit_score():
    data = request.get_json()
    username = data.get("username")
    score = data.get("score")

    if not username or score is None:
        return jsonify({"error": "Missing username or score"}), 400

    db = get_db()
    db.execute("INSERT INTO scores (username, score) VALUES (?, ?)", (username, score))
    db.commit()

    return jsonify({"status": "Score submitted"}), 200

@app.route("/api/leaderboard", methods=["GET"])
def api_leaderboard():
    db = get_db()
    cur = db.execute("SELECT username, score, timestamp FROM scores ORDER BY score DESC LIMIT 10")
    rows = cur.fetchall()
    return jsonify([dict(row) for row in rows])

@app.route("/leaderboard", methods=["GET"])
def leaderboard():
    db = get_db()
    cur = db.execute("SELECT username, score, timestamp FROM scores ORDER BY score DESC LIMIT 10")
    rows = cur.fetchall()
    return render_template("leaderboard.html", scores=rows)

# === Start the App ===
if __name__ == "__main__":
    init_db()
    app.run(debug=True)
