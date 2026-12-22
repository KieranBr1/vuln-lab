import os
import sqlite3
from flask import Flask, render_template, request, redirect, session, url_for, abort

app = Flask(__name__)
# This adds the ability to override the key, see fix.txt
app.secret_key = os.environ.get("SECRET_KEY", "backup")
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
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
        # Parameterised queries to secure challenge 1
        user = conn.execute("SELECT * FROM users WHERE username = ? AND password = ?", (username, password),).fetchone()
        conn.close()

        if user:
            # Removes the need for an auth cookie by using Flask's secret key to secure challenge 3
            session["username"] = user["username"]
            session["user_id"] = user["id"]
            return redirect(url_for("dashboard"))
        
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
    

@app.route("/admin")
def admin():
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db()
    row = conn.execute(
        "SELECT role FROM users WHERE id = ?", (session["user_id"],)
    ).fetchone()
    conn.close()

    # Accessed by the role instead of an auth cookie, secures challenge 3
    if row and row["role"] == "admin":
        return render_template("admin.html", flag="FLAG{Cookie_hack_9201}")
    return render_template("admin.html", flag=None)

@app.route("/logout")
def logout():
    # Only clears session, not the cookie as it has been deleted as part of securing challenge 3
    session.clear()
    return redirect(url_for("login"))

@app.route("/invoice/<int:invoice_id>")
def invoice(invoice_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db()
    # Checks if an invoice with this id exists for this user, secures challenge 2
    row = conn.execute("SELECT * FROM invoices WHERE id = ? AND user_id = ?",
    		(invoice_id, session["user_id"]),).fetchone()    
    conn.close()

    if row is None:
        abort(404)

    return render_template("invoice.html", invoice=row) 

if __name__ == "__main__":
    init_db()
    app.run(host=os.environ.get("HOST", "127.0.0.1"), port=int(os.environ.get("PORT", 5001)), debug=False)
