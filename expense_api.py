import sqlite3
import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()
DB_NAME = os.getenv("DB_PATH", "expense.db")


class Expense(BaseModel):
    title: str
    amount: float
    category: str
    date: str | None = None


def is_valid_amount(amount: int | float) -> bool:
    return amount > 0


def build_by_category(rows) -> dict:
    result = {}
    for row in rows:
        result[row["category"]] = row["total"]
    return result


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT,
            date TEXT
        )
    """)
    conn.commit()
    conn.close()


init_db()


@app.post("/expenses")
def create_expense(expense: Expense):
    if not is_valid_amount(expense.amount):
        raise HTTPException(status_code=400, detail="Amount must be greater than 0")

    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO expenses (title, amount, category, date) VALUES (?, ?, ?, ?)",
        (expense.title, expense.amount, expense.category, expense.date),
    )
    conn.commit()
    expense_id = cur.lastrowid
    conn.close()
    return {"expense_id": expense_id, "title": expense.title}


@app.get("/expenses")
def list_expenses(category: str | None = None):
    conn = get_connection()
    cur = conn.cursor()
    if category is None:
        cur.execute("SELECT * FROM expenses")
    else:
        cur.execute("SELECT * FROM expenses WHERE category = ?", (category,))
    rows = cur.fetchall()
    conn.close()
    return [dict(row) for row in rows]


@app.get("/expenses/{expense_id}")
def get_expense(expense_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM expenses WHERE id = ?", (expense_id,))
    row = cur.fetchone()
    conn.close()
    if row is None:
        raise HTTPException(status_code=404, detail="Expense not found")
    return dict(row)


@app.put("/expenses/{expense_id}")
def update_expense(expense_id: int, expense: Expense):
    if not is_valid_amount(expense.amount):
        raise HTTPException(status_code=400, detail="Amount must be greater than 0")

    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE expenses SET title = ?, amount = ?, category = ?, date = ? WHERE id = ?",
        (expense.title, expense.amount, expense.category, expense.date, expense_id),
    )
    updated = cur.rowcount
    conn.commit()
    conn.close()

    if updated == 0:
        raise HTTPException(status_code=404, detail="Expense not found")
    return {"message": f"Expense {expense_id} updated"}


@app.delete("/expenses/{expense_id}")
def delete_expense(expense_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    deleted = cur.rowcount
    conn.commit()
    conn.close()

    if deleted == 0:
        raise HTTPException(status_code=404, detail="Expense not found")
    return {"message": f"Expense {expense_id} deleted"}


@app.get("/summary")
def summary():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT SUM(amount) AS total FROM expenses")
    total = cur.fetchone()["total"] or 0

    cur.execute("SELECT category, SUM(amount) AS total FROM expenses GROUP BY category")
    rows = cur.fetchall()
    conn.close()

    return {"total": total, "by_category": build_by_category(rows)}
