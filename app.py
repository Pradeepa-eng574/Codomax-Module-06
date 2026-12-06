from flask import Flask, render_template, request, redirect
import sqlite3
import os

app = Flask(__name__)

DATABASE = "expenses.db"


# Database connection
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# Create database table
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


# Home page
@app.route("/")
def home():
    conn = get_db()

    expenses = conn.execute(
        "SELECT * FROM expenses ORDER BY id DESC"
    ).fetchall()

    total = conn.execute(
        "SELECT SUM(amount) FROM expenses"
    ).fetchone()[0]

    conn.close()

    return render_template(
        "index.html",
        expenses=expenses,
        total=total or 0
    )


# Add expense
@app.route("/add", methods=["POST"])
def add():
    title = request.form.get("title", "").strip()
    category = request.form.get("category", "").strip()

    try:
        amount = float(request.form.get("amount", 0))

        if not title or not category or amount <= 0:
            return redirect("/")

    except (ValueError, TypeError):
        return redirect("/")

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

    return redirect("/")


# Delete expense
@app.route("/delete/<int:id>", methods=["GET", "POST"])
def delete(id):
    conn = get_db()

    conn.execute(
        "DELETE FROM expenses WHERE id = ?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/")


# Health check
@app.route("/health")
def health():
    return {"status": "healthy"}


# Initialize database
create_table()


# Run application locally
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
