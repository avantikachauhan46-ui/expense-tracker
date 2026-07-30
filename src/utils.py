"""
utils.py
--------
Small, reusable helper functions used across the project:
validation of user input (dates, amounts) and date-handling helpers.

Keeping these separate from the GUI/manager keeps the rest of the
codebase clean and makes the validators independently testable.
"""

from datetime import datetime

DATE_FORMAT = "%d-%m-%Y"


class ValidationError(Exception):
    """Raised when user-supplied input fails validation."""
    pass


def validate_date(date_str: str) -> str:
    """Validate a date string is in DD-MM-YYYY format.

    Returns the cleaned date string if valid.
    Raises ValidationError otherwise.
    """
    date_str = date_str.strip()
    if not date_str:
        raise ValidationError("Date cannot be empty.")
    try:
        datetime.strptime(date_str, DATE_FORMAT)
    except ValueError:
        raise ValidationError(
            f"Invalid date '{date_str}'. Please use DD-MM-YYYY (e.g. 30-07-2026)."
        )
    return date_str


def validate_amount(amount_str: str) -> float:
    """Validate that a string represents a positive number.

    Returns the amount as a float if valid.
    Raises ValidationError otherwise.
    """
    amount_str = amount_str.strip()
    if not amount_str:
        raise ValidationError("Amount cannot be empty.")
    try:
        amount = float(amount_str)
    except ValueError:
        raise ValidationError(f"Amount must be a number, got '{amount_str}'.")

    if amount <= 0:
        raise ValidationError("Amount must be a positive number.")
    return amount


def validate_text(value: str, field_name: str) -> str:
    """Validate a plain text field (expense name / category) is not empty."""
    value = value.strip()
    if not value:
        raise ValidationError(f"{field_name} cannot be empty.")
    return value


def today_str() -> str:
    """Return today's date formatted as DD-MM-YYYY."""
    return datetime.now().strftime(DATE_FORMAT)


def parse_date(date_str: str) -> datetime:
    """Parse a DD-MM-YYYY string into a datetime object (for sorting/filtering)."""
    return datetime.strptime(date_str.strip(), DATE_FORMAT)
