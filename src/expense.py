"""
expense.py
----------
Defines the Expense class — a single record in the tracker.

This is the "model" in a simple MVC-like split:
    expense.py          -> data model
    expense_manager.py   -> business logic + CSV persistence
    gui.py               -> presentation (Tkinter)
"""

from dataclasses import dataclass


@dataclass
class Expense:
    """Represents a single expense entry.

    Attributes:
        date (str): Date in DD-MM-YYYY format.
        category (str): Category label, e.g. 'Food', 'Travel'.
        name (str): Short description of the expense.
        amount (float): Amount spent (always stored as a positive float).
    """

    date: str
    category: str
    name: str
    amount: float

    def to_row(self) -> list:
        """Convert this expense into a list of strings ready for CSV writing.

        The CSV column order matches the spec: Date, Category, Expense, Amount
        """
        return [self.date, self.category, self.name, f"{self.amount:.2f}"]

    @staticmethod
    def from_row(row: list) -> "Expense":
        """Build an Expense object from a raw CSV row.

        Raises:
            ValueError: if the row doesn't have exactly 4 columns or the
                        amount column isn't a valid number.
        """
        if len(row) != 4:
            raise ValueError(f"Malformed row (expected 4 columns): {row}")

        date, category, name, amount = row
        return Expense(
            date=date.strip(),
            category=category.strip(),
            name=name.strip(),
            amount=float(amount),
        )

    def __str__(self) -> str:
        return f"{self.date} | {self.category:<12} | {self.name:<20} | ₹{self.amount:,.2f}"
