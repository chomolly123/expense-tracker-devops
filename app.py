import os
import psycopg2
from flask import Flask, jsonify, request

app = Flask(__name__)

def get_db_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "db"),
        database=os.getenv("DB_NAME", "expenses_db"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", "secretpassword")
    )

def init_db():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id SERIAL PRIMARY KEY,
            title VARCHAR(150) NOT NULL,
            amount NUMERIC(10, 2) NOT NULL,
            category VARCHAR(80) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)
    conn.commit()
    cur.close()
    conn.close()

@app.route("/api/health")
def health():
    return jsonify({"status": "healthy", "service": "expense-tracker-api"})

@app.route("/api/expenses", methods=["GET"])
def get_expenses():
    init_db()
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, title, amount, category, created_at FROM expenses ORDER BY id DESC;")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    items = [
        {
            "id": r[0],
            "title": r[1],
            "amount": float(r[2]),
            "category": r[3],
            "created_at": r[4].strftime("%Y-%m-%d %H:%M")
        }
        for r in rows
    ]
    total = sum(item["amount"] for item in items)
    return jsonify({"expenses": items, "total": round(total, 2)})

@app.route("/api/expenses", methods=["POST"])
def add_expense():
    data = request.get_json() or {}
    title = data.get("title")
    amount = data.get("amount")
    category = data.get("category")

    if not title or amount is None or not category:
        return jsonify({"error": "title, amount, and category are required"}), 400

    init_db()
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO expenses (title, amount, category) VALUES (%s, %s, %s) RETURNING id;",
        (title, amount, category)
    )
    new_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"id": new_id, "title": title, "amount": float(amount), "category": category}), 201

@app.route("/api/expenses/<int:expense_id>", methods=["DELETE"])
def delete_expense(expense_id):
    init_db()
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM expenses WHERE id = %s RETURNING id;", (expense_id,))
    deleted = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()
    if not deleted:
        return jsonify({"error": "Expense not found"}), 404
    return jsonify({"message": f"Expense {expense_id} deleted"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
