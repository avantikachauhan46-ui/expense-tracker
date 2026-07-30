"""
expense_manager.py
-------------------
The ExpenseManager class is the heart of the application's business logic.
It owns the in-memory list of Expense objects and is responsible for:

    - Loading expenses from a CSV file on startup
    - Saving expenses back to CSV whenever data changes
    - Adding / deleting expenses
    - Searching by keyword
    - Filtering by a single date or a date range
    - Calculating totals and category-wise summaries

Keeping ALL of this out of the GUI file means the logic can be reused,
unit-tested, or swapped onto a different frontend without changes.
"""

import csv
import os
import logging
from datetime import datetime

from src.expense import Expense
from src.utils import parse_date

logger = logging.getLogger(__name__)

CSV_HEADER = ["Date", "Category", "Expense", "Amount"]


class ExpenseManager:
    """Manages loading, saving, and manipulating a collection of Expenses."""

    def __init__(self, filepath: str):
        self.filepath = filepath
        self.expenses: list[Expense] = []
        self._ensure_file_exists()
        self.load_from_csv()

    # ------------------------------------------------------------------ #
    # File setup
    # ------------------------------------------------------------------ #
    def _ensure_file_exists(self) -> None:
        """Create the data folder / CSV file (with header) if missing."""
        folder = os.path.dirname(self.filepath)
        if folder and not os.path.exists(folder):
            os.makedirs(folder, exist_ok=True)

        if not os.path.exists(self.filepath):
            with open(self.filepath, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(CSV_HEADER)
            logger.info("Created new CSV file at %s", self.filepath)

    # ------------------------------------------------------------------ #
    # CSV Read / Write
    # ------------------------------------------------------------------ #
    def load_from_csv(self) -> None:
        """Load all expenses from the CSV file into memory.

        Malformed rows are skipped (and logged) rather than crashing
        the whole application — this keeps the app resilient to a
        hand-edited or corrupted CSV file.
        """
        self.expenses = []
        try:
            with open(self.filepath, "r", newline="", encoding="utf-8") as f:
                reader = csv.reader(f)
                rows = list(reader)
        except FileNotFoundError:
            logger.warning("CSV file not found at load time: %s", self.filepath)
            return
        except OSError as e:
            logger.error("Could not read CSV file: %s", e)
            raise

        if not rows:
            return

        # Skip header row
        data_rows = rows[1:] if rows[0] == CSV_HEADER else rows

        for i, row in enumerate(data_rows, start=2):
            if not row:
                continue
            try:
                self.expenses.append(Expense.from_row(row))
            except ValueError as e:
                logger.warning("Skipping malformed row %d: %s (%s)", i, row, e)

        # Keep expenses sorted chronologically
        self._sort_by_date()

    def save_to_csv(self) -> None:
        """Write the current in-memory expense list back to the CSV file."""
        try:
            with open(self.filepath, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(CSV_HEADER)
                for expense in self.expenses:
                    writer.writerow(expense.to_row())
        except OSError as e:
            logger.error("Could not write CSV file: %s", e)
            raise

    def _sort_by_date(self) -> None:
        try:
            self.expenses.sort(key=lambda e: parse_date(e.date))
        except ValueError:
            # If some dates are unparsable, leave order as-is rather than crash.
            logger.warning("Could not sort expenses by date; leaving original order.")

    # ------------------------------------------------------------------ #
    # CRUD operations
    # ------------------------------------------------------------------ #
    def add_expense(self, expense: Expense) -> None:
        """Add a new expense, keep the list sorted, and persist to disk."""
        self.expenses.append(expense)
        self._sort_by_date()
        self.save_to_csv()
        logger.info("Added expense: %s", expense)

    def delete_expense(self, index: int) -> Expense:
        """Delete the expense at the given index (0-based) and persist.

        Returns the deleted Expense for confirmation messages.
        Raises IndexError if the index is invalid.
        """
        if index < 0 or index >= len(self.expenses):
            raise IndexError("Invalid expense index for deletion.")
        removed = self.expenses.pop(index)
        self.save_to_csv()
        logger.info("Deleted expense: %s", removed)
        return removed

    def get_all(self) -> list:
        """Return all expenses (already sorted by date)."""
        return list(self.expenses)

    # ------------------------------------------------------------------ #
    # Search & Filter
    # ------------------------------------------------------------------ #
    def search(self, keyword: str) -> list:
        """Case-insensitive search across name and category fields."""
        keyword = keyword.strip().lower()
        if not keyword:
            return self.get_all()
        return [
            e for e in self.expenses
            if keyword in e.name.lower() or keyword in e.category.lower()
        ]

    def filter_by_date(self, date_str: str) -> list:
        """Return all expenses that match a single exact date (DD-MM-YYYY)."""
        return [e for e in self.expenses if e.date == date_str.strip()]

    def filter_by_date_range(self, start_str: str, end_str: str) -> list:
        """Return all expenses between two dates (inclusive)."""
        start = parse_date(start_str)
        end = parse_date(end_str)
        if start > end:
            start, end = end, start
        return [e for e in self.expenses if start <= parse_date(e.date) <= end]

    # ------------------------------------------------------------------ #
    # Totals & Summary
    # ------------------------------------------------------------------ #
    def total(self) -> float:
        """Return the total of all expenses."""
        return sum(e.amount for e in self.expenses)

    def total_by_category(self) -> dict:
        """Return a dict of {category: total_amount}, sorted by amount descending."""
        totals: dict = {}
        for e in self.expenses:
            totals[e.category] = totals.get(e.category, 0.0) + e.amount
        return dict(sorted(totals.items(), key=lambda kv: kv[1], reverse=True))

    def expense_count(self) -> int:
        return len(self.expenses)
