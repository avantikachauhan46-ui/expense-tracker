"""
main.py
-------
Entry point for the Personal Expense Tracker application.

Run this file to launch the GUI:

    python main.py

Responsibilities of this file (kept intentionally thin):
    1. Set up logging (so errors are recorded to logs/error.log).
    2. Resolve the path to the CSV data file.
    3. Create the Tkinter root window and launch the app.
    4. Catch any unexpected top-level exception so the app never
       crashes with a raw traceback in the user's face.
"""

import os
import sys
import logging
import tkinter as tk
from tkinter import messagebox

# Make sure "src" is importable regardless of the working directory
# the script is launched from.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from src.gui import ExpenseTrackerApp  # noqa: E402  (import after sys.path fix)

DATA_DIR = os.path.join(BASE_DIR, "data")
LOG_DIR = os.path.join(BASE_DIR, "logs")
CSV_PATH = os.path.join(DATA_DIR, "expenses.csv")
LOG_PATH = os.path.join(LOG_DIR, "error.log")


def setup_logging():
    os.makedirs(LOG_DIR, exist_ok=True)
    logging.basicConfig(
        filename=LOG_PATH,
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )


def main():
    setup_logging()
    logger = logging.getLogger("main")

    try:
        root = tk.Tk()
        app = ExpenseTrackerApp(root, CSV_PATH)
        root.mainloop()
    except Exception as e:  # noqa: BLE001 - last line of defense
        logger.exception("Fatal error while running the application")
        try:
            messagebox.showerror(
                "Fatal Error",
                f"The application encountered an unexpected error and must close:\n\n{e}\n\n"
                f"See logs/error.log for details.",
            )
        except Exception:
            # If even Tkinter itself is broken, fall back to console output.
            print(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
