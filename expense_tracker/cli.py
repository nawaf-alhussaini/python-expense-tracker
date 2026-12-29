"""Command-line interface built with argparse."""

from __future__ import annotations

import argparse
import sys
from datetime import date

from .database import ExpenseDatabase


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="expense-tracker",
        description="Track personal expenses with SQLite storage and reports.",
    )
    parser.add_argument(
        "--db", default="expenses.db", help="Path to the SQLite database file."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    add = subparsers.add_parser("add", help="Add a new expense.")
    add.add_argument("title", help="Expense title, e.g. 'Groceries'.")
    add.add_argument("amount", type=float, help="Amount in SAR, e.g. 120.50.")
    add.add_argument("category", help="Category, e.g. Food, Transport, Bills.")
    add.add_argument("--date", help="Date in YYYY-MM-DD format (default: today).")
    add.add_argument("--note", default="", help="Optional note.")

    listing = subparsers.add_parser("list", help="List expenses.")
    listing.add_argument("--category", help="Filter by category.")
    listing.add_argument("--month", help="Filter by month, YYYY-MM.")

    delete = subparsers.add_parser("delete", help="Delete an expense by id.")
    delete.add_argument("id", type=int, help="Expense id to delete.")

    report = subparsers.add_parser("report", help="Show a monthly report.")
    report.add_argument(
        "--month",
        default=date.today().strftime("%Y-%m"),
        help="Month in YYYY-MM format (default: current month).",
    )

    subparsers.add_parser("demo", help="Insert sample data and print a report.")
    return parser


def _print_expenses(expenses) -> None:
    if not expenses:
        print("No expenses found.")
        return
    for expense in expenses:
        print(expense)
    print(f"Total: SAR {sum(e.amount for e in expenses):.2f} ({len(expenses)} expenses)")


def _print_report(db: ExpenseDatabase, month: str) -> None:
    report = db.monthly_report(month)
    print(f"=== Monthly report: {month} ===")
    print(f"Expenses: {report['count']} | Total: SAR {report['total']:.2f}")
    if report["by_category"]:
        print("\nBy category:")
        for category, total, count in report["by_category"]:
            share = (total / report["total"] * 100) if report["total"] else 0
            print(f"  {category:<15} SAR {total:>9.2f}  ({count} items, {share:.1f}%)")
    print()
    _print_expenses(report["expenses"])


def _run_demo(db: ExpenseDatabase) -> None:
    today = date.today()
    samples = [
        ("Groceries", 185.50, "Food", "Weekly shopping"),
        ("Fuel", 120.00, "Transport", ""),
        ("Internet bill", 230.00, "Bills", "Monthly subscription"),
        ("Coffee", 18.00, "Food", ""),
        ("Online course", 149.00, "Education", "Python course"),
    ]
    for title, amount, category, note in samples:
        db.add_expense(title, amount, category, today, note)
    print("Sample expenses added.\n")
    _print_report(db, today.strftime("%Y-%m"))


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    with ExpenseDatabase(args.db) as db:
        try:
            if args.command == "add":
                expense_date = date.fromisoformat(args.date) if args.date else None
                expense = db.add_expense(
                    args.title, args.amount, args.category, expense_date, args.note
                )
                print(f"Added: {expense}")
            elif args.command == "list":
                _print_expenses(db.list_expenses(args.category, args.month))
            elif args.command == "delete":
                if db.delete_expense(args.id):
                    print(f"Deleted expense #{args.id}.")
                else:
                    print(f"No expense found with id {args.id}.")
                    return 1
            elif args.command == "report":
                _print_report(db, args.month)
            elif args.command == "demo":
                _run_demo(db)
        except ValueError as error:
            print(f"Error: {error}", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
