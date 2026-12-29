"""SQLite persistence layer for expenses."""

from __future__ import annotations

import sqlite3
from datetime import date
from pathlib import Path

from .models import Expense


class ExpenseDatabase:
    """Small repository class wrapping all SQLite access.

    Using a dedicated class keeps SQL in one place and makes the
    application easy to test with a temporary database file.
    """

    def __init__(self, db_path: str | Path = "expenses.db") -> None:
        self.db_path = str(db_path)
        self._connection = sqlite3.connect(self.db_path)
        self._connection.row_factory = sqlite3.Row
        self._create_table()

    def _create_table(self) -> None:
        self._connection.execute(
            """
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                amount REAL NOT NULL CHECK (amount > 0),
                category TEXT NOT NULL,
                expense_date TEXT NOT NULL,
                note TEXT DEFAULT ''
            )
            """
        )
        self._connection.commit()

    # --- Create ---------------------------------------------------------
    def add_expense(
        self,
        title: str,
        amount: float,
        category: str,
        expense_date: date | None = None,
        note: str = "",
    ) -> Expense:
        expense = Expense(
            id=None,
            title=title,
            amount=amount,
            category=category,
            expense_date=expense_date or date.today(),
            note=note,
        )
        cursor = self._connection.execute(
            "INSERT INTO expenses (title, amount, category, expense_date, note)"
            " VALUES (?, ?, ?, ?, ?)",
            (
                expense.title,
                expense.amount,
                expense.category,
                expense.expense_date.isoformat(),
                expense.note,
            ),
        )
        self._connection.commit()
        expense.id = cursor.lastrowid
        return expense

    # --- Read -----------------------------------------------------------
    def _row_to_expense(self, row: sqlite3.Row) -> Expense:
        return Expense(
            id=row["id"],
            title=row["title"],
            amount=row["amount"],
            category=row["category"],
            expense_date=date.fromisoformat(row["expense_date"]),
            note=row["note"] or "",
        )

    def list_expenses(
        self, category: str | None = None, month: str | None = None
    ) -> list[Expense]:
        """List expenses, optionally filtered by category and/or month (YYYY-MM)."""
        query = "SELECT * FROM expenses WHERE 1 = 1"
        params: list[str] = []
        if category:
            query += " AND category = ? COLLATE NOCASE"
            params.append(category.strip().title())
        if month:
            query += " AND strftime('%Y-%m', expense_date) = ?"
            params.append(month)
        query += " ORDER BY expense_date DESC, id DESC"
        rows = self._connection.execute(query, params).fetchall()
        return [self._row_to_expense(row) for row in rows]

    def get_expense(self, expense_id: int) -> Expense | None:
        row = self._connection.execute(
            "SELECT * FROM expenses WHERE id = ?", (expense_id,)
        ).fetchone()
        return self._row_to_expense(row) if row else None

    # --- Delete ---------------------------------------------------------
    def delete_expense(self, expense_id: int) -> bool:
        cursor = self._connection.execute(
            "DELETE FROM expenses WHERE id = ?", (expense_id,)
        )
        self._connection.commit()
        return cursor.rowcount > 0

    # --- Reports --------------------------------------------------------
    def total(self, month: str | None = None) -> float:
        if month:
            row = self._connection.execute(
                "SELECT COALESCE(SUM(amount), 0) AS total FROM expenses"
                " WHERE strftime('%Y-%m', expense_date) = ?",
                (month,),
            ).fetchone()
        else:
            row = self._connection.execute(
                "SELECT COALESCE(SUM(amount), 0) AS total FROM expenses"
            ).fetchone()
        return round(float(row["total"]), 2)

    def totals_by_category(self, month: str | None = None) -> list[tuple[str, float, int]]:
        """Return (category, total_amount, count) rows, highest total first."""
        query = (
            "SELECT category, SUM(amount) AS total, COUNT(*) AS count"
            " FROM expenses"
        )
        params: list[str] = []
        if month:
            query += " WHERE strftime('%Y-%m', expense_date) = ?"
            params.append(month)
        query += " GROUP BY category ORDER BY total DESC"
        rows = self._connection.execute(query, params).fetchall()
        return [(row["category"], round(float(row["total"]), 2), row["count"]) for row in rows]

    def monthly_report(self, month: str) -> dict:
        """Summary for one month in YYYY-MM format."""
        expenses = self.list_expenses(month=month)
        return {
            "month": month,
            "count": len(expenses),
            "total": self.total(month=month),
            "by_category": self.totals_by_category(month=month),
            "expenses": expenses,
        }

    def close(self) -> None:
        self._connection.close()

    def __enter__(self) -> "ExpenseDatabase":
        return self

    def __exit__(self, *exc_info) -> None:
        self.close()
