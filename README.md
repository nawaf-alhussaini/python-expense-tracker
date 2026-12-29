# Python Expense Tracker

A command-line expense tracking application written in Python with SQLite persistence. Record daily expenses, filter them by category or month, and generate monthly reports with per-category breakdowns — all using only the Python standard library.

## Features

- Add expenses with title, amount (SAR), category, date, and optional note
- List expenses with filters by category and/or month (`YYYY-MM`)
- Delete expenses by id
- Monthly report: total spending, expense count, and category breakdown with percentages
- Input validation (non-empty title/category, positive amount)
- Demo mode that inserts sample data and prints a report
- Automated unit tests with `unittest` against a temporary database

## Technologies

- Python 3.10+ (dataclasses, `argparse`, type hints)
- SQLite via the built-in `sqlite3` module
- No external dependencies

## Project Structure

```
python-expense-tracker/
├── main.py                        # Entry point
├── expense_tracker/
│   ├── __init__.py
│   ├── models.py                  # Expense dataclass with validation
│   ├── database.py                # SQLite repository (CRUD + reports)
│   └── cli.py                     # argparse command-line interface
├── tests/
│   └── test_expense_tracker.py    # Unit tests
├── requirements.txt               # Empty: standard library only
├── README.md
├── LICENSE
└── .gitignore
```

The design separates concerns: `models.py` defines and validates the data, `database.py` owns all SQL, and `cli.py` only handles user interaction — so the core logic is fully testable without the CLI.

## Getting Started

Requirements: Python 3.10 or newer.

```bash
git clone https://github.com/nawaf-alhussaini/python-expense-tracker.git
cd python-expense-tracker

# See it in action with sample data
python3 main.py demo

# Add an expense
python3 main.py add "Groceries" 185.50 Food --note "Weekly shopping"
python3 main.py add "Fuel" 120 Transport --date 2026-12-29

# List expenses (optionally filtered)
python3 main.py list
python3 main.py list --category Food
python3 main.py list --month 2026-12

# Monthly report
python3 main.py report --month 2026-12

# Delete an expense
python3 main.py delete 3

# Use a custom database file
python3 main.py --db my_expenses.db list
```

## Running Tests

```bash
python3 -m unittest discover -s tests -v
```

## Example Output

```
=== Monthly report: 2026-12 ===
Expenses: 5 | Total: SAR 702.50

By category:
  Bills           SAR    230.00  (1 items, 32.7%)
  Food            SAR    203.50  (2 items, 29.0%)
  Education       SAR    149.00  (1 items, 21.2%)
  Transport       SAR    120.00  (1 items, 17.1%)
```

## Future Improvements

- Budgets per category with overspending alerts
- Export to CSV
- Charts with matplotlib and a simple web dashboard

## Author

Nawaf Odeh Hudairi Al-Hussaini — Software Engineer, Riyadh, Saudi Arabia.
GitHub: https://github.com/nawaf-alhussaini

## License

This project is licensed under the [MIT License](LICENSE).
