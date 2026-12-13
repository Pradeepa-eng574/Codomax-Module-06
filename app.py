from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import os

app = Flask(__name__)

DATABASE = "expenses.db"


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def create_table():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# Home Page
@app.route("/")
def home():
    conn = get_db()

    total = conn.execute(
        "SELECT SUM(amount) FROM expenses"
    ).fetchone()[0]

    conn.close()

    return render_template("home.html", total=total or 0)


# Add Expense Page
@app.route("/add", methods=["GET", "POST"])
def add():
    if request.method == "POST":

        title = request.form.get("title", "").strip()
        category = request.form.get("category", "").strip()

        try:
            amount = float(request.form.get("amount", 0))

            if not title or not category or amount <= 0:
                return redirect(url_for("add"))

        except (ValueError, TypeError):
            return redirect(url_for("add"))

        conn = get_db()

        conn.execute(
            """
            INSERT INTO expenses (title, amount, category)
            VALUES (?, ?, ?)
            """,
            (title, amount, category)
        )

        conn.commit()
        conn.close()

        return redirect(url_for("history"))

    return render_template("add_expense.html")


# Expense History Page
@app.route("/history")
def history():
    conn = get_db()

    expenses = conn.execute(
        "SELECT * FROM expenses ORDER BY id DESC"
    ).fetchall()

    conn.close()

    return render_template("history.html", expenses=expenses)


# Delete Expense
@app.route("/delete/<int:id>", methods=["POST"])
def delete(id):
    conn = get_db()

    conn.execute(
        "DELETE FROM expenses WHERE id = ?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("history"))


# Dashboard Page
@app.route("/dashboard")
def dashboard():
    conn = get_db()

    total = conn.execute(
        "SELECT SUM(amount) FROM expenses"
    ).fetchone()[0]

    categories = conn.execute("""
        SELECT category, SUM(amount) AS total
        FROM expenses
        GROUP BY category
        ORDER BY total DESC
    """).fetchall()

    conn.close()

    return render_template(
        "dashboard.html",
        total=total or 0,
        categories=categories
    )


# About Project Page
@app.route("/about")
def about():
    return render_template("about.html")


# Health Check
@app.route("/health")
def health():
    return {"status": "healthy"}


create_table()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
