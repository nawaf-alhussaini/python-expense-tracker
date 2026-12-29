"""Unit tests for the expense tracker (standard-library unittest)."""

import tempfile
import unittest
from datetime import date
from pathlib import Path

from expense_tracker.database import ExpenseDatabase
from expense_tracker.models import Expense


class ExpenseModelTest(unittest.TestCase):
    def test_valid_expense_is_normalized(self):
        expense = Expense(None, "  Groceries ", 99.999, "food", date(2026, 12, 1))
        self.assertEqual(expense.title, "Groceries")
        self.assertEqual(expense.category, "Food")
        self.assertEqual(expense.amount, 100.0)

    def test_invalid_values_raise(self):
        with self.assertRaises(ValueError):
            Expense(None, "", 10, "Food", date.today())
        with self.assertRaises(ValueError):
            Expense(None, "X", 0, "Food", date.today())
        with self.assertRaises(ValueError):
            Expense(None, "X", 10, " ", date.today())


class ExpenseDatabaseTest(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db = ExpenseDatabase(Path(self.temp_dir.name) / "test.db")

    def tearDown(self):
        self.db.close()
        self.temp_dir.cleanup()

    def test_add_and_list(self):
        added = self.db.add_expense("Groceries", 150.0, "Food", date(2026, 12, 5))
        self.assertIsNotNone(added.id)
        expenses = self.db.list_expenses()
        self.assertEqual(len(expenses), 1)
        self.assertEqual(expenses[0].title, "Groceries")

    def test_filter_by_category_and_month(self):
        self.db.add_expense("Groceries", 150.0, "Food", date(2026, 12, 5))
        self.db.add_expense("Fuel", 100.0, "Transport", date(2026, 12, 6))
        self.db.add_expense("Old bill", 80.0, "Bills", date(2026, 11, 1))
        self.assertEqual(len(self.db.list_expenses(category="food")), 1)
        self.assertEqual(len(self.db.list_expenses(month="2026-12")), 2)

    def test_delete(self):
        added = self.db.add_expense("Coffee", 18.0, "Food", date(2026, 12, 5))
        self.assertTrue(self.db.delete_expense(added.id))
        self.assertFalse(self.db.delete_expense(added.id))
        self.assertEqual(self.db.list_expenses(), [])

    def test_reports(self):
        self.db.add_expense("Groceries", 150.0, "Food", date(2026, 12, 5))
        self.db.add_expense("Restaurant", 50.0, "Food", date(2026, 12, 7))
        self.db.add_expense("Fuel", 100.0, "Transport", date(2026, 12, 6))
        self.assertEqual(self.db.total(month="2026-12"), 300.0)
        by_category = self.db.totals_by_category(month="2026-12")
        self.assertEqual(by_category[0], ("Food", 200.0, 2))
        report = self.db.monthly_report("2026-12")
        self.assertEqual(report["count"], 3)
        self.assertEqual(report["total"], 300.0)


if __name__ == "__main__":
    unittest.main()
