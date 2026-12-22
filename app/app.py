import os
import sqlite3
from flask import Flask, render_template, request, redirect, session, url_for, abort, make_response
import base64

app = Flask(__name__)
app.secret_key = "dev-only-key"
DB = os.path.join(os.path.dirname(__file__), "users.db")


def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute("DROP TABLE IF EXISTS users")
    conn.execute(
        "CREATE TABLE users (id INTEGER PRIMARY KEY, "
        "username TEXT, password TEXT, role TEXT)"
    )
    users = [
        ("alice", "alicepass1", "user"),
        ("bob", "bobpass2", "user"),
        ("carol", "carolpass3", "user"),
        ("admin", "x7Qm-fake-admin-pw", "admin"),
        ("secret", "A38bOn2D9hjiudOj9d82yhb", "user")
    ]
    conn.executemany(
        "INSERT INTO users (username, password, role) VALUES (?, ?, ?)", users
    )
    conn.execute("DROP TABLE IF EXISTS invoices")
    conn.execute("CREATE TABLE invoices (id INTEGER PRIMARY KEY, user_id INTEGER, description TEXT, amount REAL)")
    transactions = [
        (1001, 1, "web hosting", 20.00),
        (1002, 2, "domain renewal", 12.00),
        (1003, 3, "consulting", 90.00),
        (1004, 4, "test transaction", 0.00),
        (1005, 5, "FLAG{IDOR_hack_0902}", 0.00),
    ]
    conn.executemany(
            "INSERT INTO invoices (id, user_id, description, amount) VALUES (?, ?, ?, ?)", transactions
        )

    conn.commit()
    conn.close()


@app.route("/")
def index():
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        conn = get_db()
        user = conn.execute(
            f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
        ).fetchone()
        conn.close()

        # Prevents users using a union SQL injection to access the invoice of another user
        if user:
            conn = get_db()
            user = conn.execute("SELECT * FROM users WHERE username = ?", (user["username"],)).fetchone()
            conn.close()
                                 
        # used to prevent IDOR vulnerability being solved by the SQL vulnerability
        if user and user["username"] == "secret":
                user = None

        if user:
            session["username"] = user["username"]
            session["user_id"] = user["id"]

            raw = f"user={user['username']};role=user"
            value = base64.b64encode(raw.encode()).decode()
            resp = make_response(redirect(url_for("dashboard")))
            resp.set_cookie("auth", value)

            return resp
        error = "Invalid username or password"
    return render_template("login.html", error=error)


@app.route("/dashboard")
def dashboard():
    if "username" not in session:
        return redirect(url_for("login"))

    conn = get_db()
    rows = conn.execute("SELECT * FROM invoices WHERE user_id=?", (session["user_id"],)).fetchall()
    conn.close()
    
    return render_template("dashboard.html", username=session["username"], invoices=rows)

def split_dict(text):
    pairs = text.split(";")
    result = {}
    for pair in pairs:
        key, value = pair.split("=")
        result[key] = value
    return result
     

@app.route("/admin")
def admin():
    if "user_id" not in session:
            return redirect(url_for("login"))

    role = None
    try:
        cookie = request.cookies.get("auth", "")
        decoded_cookie = base64.b64decode(cookie).decode()
        role = split_dict(decoded_cookie).get("role")
    except ValueError:
        pass

    if role == "admin":
        return render_template("admin.html", flag="FLAG{Cookie_hack_9201}")
    return render_template("admin.html", flag=None)

@app.route("/logout")
def logout():
    session.clear()
    resp = make_response(redirect(url_for("login")))
    resp.delete_cookie("auth")
    return resp

@app.route("/invoice/<int:invoice_id>")
def invoice(invoice_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db()
    row = conn.execute("SELECT * FROM invoices WHERE id=?", (invoice_id,)).fetchone()
    conn.close()

    if row is None:
        abort(404)

    return render_template("invoice.html", invoice=row) 

if __name__ == "__main__":
    init_db()
    app.run(host=os.environ.get("HOST", "127.0.0.1"), port=int(os.environ.get("PORT", 5000)), debug=False)
