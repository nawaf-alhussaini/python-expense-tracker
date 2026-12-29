"""Data model for a single expense."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date


@dataclass
class Expense:
    """One expense record stored in the database."""

    id: int | None
    title: str
    amount: float
    category: str
    expense_date: date
    note: str = ""

    def __post_init__(self) -> None:
        if not self.title or not self.title.strip():
            raise ValueError("Expense title must not be empty.")
        if self.amount <= 0:
            raise ValueError("Expense amount must be greater than zero.")
        if not self.category or not self.category.strip():
            raise ValueError("Expense category must not be empty.")
        self.title = self.title.strip()
        self.category = self.category.strip().title()
        self.amount = round(float(self.amount), 2)

    def __str__(self) -> str:
        note = f" — {self.note}" if self.note else ""
        return (
            f"#{self.id} | {self.expense_date.isoformat()} | "
            f"{self.category:<12} | SAR {self.amount:>9.2f} | {self.title}{note}"
        )
