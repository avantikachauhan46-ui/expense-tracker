# 💰 Personal Expense Tracker

A desktop expense tracker built with **Python + Tkinter**, storing data in **CSV** —
no database, no external dependencies, just the Python standard library.

Built as a portfolio project to demonstrate variables, functions, OOP, file
handling, exception handling, modules, CSV, GUI programming, and date handling
all working together in one real application.

---

## ✨ Features

| Feature | Description |
|---|---|
| 💰 Add Expense | Add a new expense with name, amount, category, and date |
| 📋 View Expenses | View all recorded expenses in a sortable table |
| 🔍 Search Expense | Search by expense name or category (case-insensitive) |
| 🗑 Delete Expense | Select a row in the table and delete it |
| 📅 Filter by Date | Filter expenses by a single date or a date range |
| 📊 Total Expenses | Live running total shown at the bottom of the window |
| 💾 Save to CSV | Every change is immediately persisted to `data/expenses.csv` |
| 📂 Load CSV Automatically | Existing data loads automatically on startup |
| 📈 Expense Summary | Category-wise breakdown with percentage of total spend |
| 🚪 Exit | Safely saves data and closes the app |

---

## 🖼 Preview

> Add a screenshot of the running app here after your first launch —
> save it into the `screenshots/` folder and reference it below:
>
> `![App Screenshot](screenshots/main_window.png)`

---

## 🗂 Project Structure

```
expense-tracker/
│
├── main.py                 # Entry point — run this file
├── requirements.txt         # No external deps (stdlib only)
├── README.md
├── LICENSE
├── .gitignore
│
├── src/                     # Application source package
│   ├── __init__.py
│   ├── expense.py           # Expense data model (dataclass)
│   ├── expense_manager.py   # CSV I/O + business logic (CRUD, search, filter, totals)
│   ├── gui.py                # Tkinter GUI (all widgets & event handlers)
│   └── utils.py              # Input validation & date helpers
│
├── data/
│   └── expenses.csv          # CSV data store (auto-created if missing)
│
├── logs/
│   └── error.log              # Runtime errors are logged here (auto-created)
│
└── screenshots/                # Put your app screenshots here for the README
```

This layout separates **model** (`expense.py`), **logic/persistence**
(`expense_manager.py`), and **presentation** (`gui.py`) — a lightweight
MVC-style split that makes the codebase easy to navigate and extend.

---

## 🧠 Concepts Demonstrated

- ✅ Variables & data types
- ✅ Functions & default arguments
- ✅ Object-Oriented Programming (`Expense`, `ExpenseManager`, `ExpenseTrackerApp` classes, `@dataclass`)
- ✅ File handling (reading/writing CSV, auto-creating folders/files)
- ✅ Exception handling (custom `ValidationError`, `try/except` around every I/O and user-input path)
- ✅ Modules (project split across `expense.py`, `expense_manager.py`, `gui.py`, `utils.py`)
- ✅ CSV read/write via the `csv` module
- ✅ GUI programming with Tkinter/ttk (Entry, Button, Treeview table, dialogs)
- ✅ Date & time handling (validation, sorting, range filtering via `datetime`)
- ✅ Lists & list comprehensions (search/filter logic)
- ✅ Logging (`logging` module writes errors to `logs/error.log`)

---

## 🚀 Getting Started

### 1. Prerequisites
- Python **3.9+**
- Tkinter (bundled with Python on Windows/macOS; on Linux install via
  `sudo apt install python3-tk` if missing)

### 2. Clone & Run

```bash
git clone https://github.com/<your-username>/expense-tracker.git
cd expense-tracker
python main.py
```

No `pip install` needed — the project uses only the Python standard library.

### 3. Open in VS Code

```bash
code .
```

Then just run `main.py` (▶ Run button, or `F5` with the Python extension installed).

---

## 📄 CSV Format

Data is stored in `data/expenses.csv` with this structure:

```
Date,Category,Expense,Amount
30-07-2026,Food,Burger,250.00
30-07-2026,Travel,Bus,120.00
31-07-2026,Shopping,Shoes,1800.00
```

- **Date** — `DD-MM-YYYY` format
- The file and its header are created automatically the first time the app runs
  if `data/expenses.csv` doesn't already exist.

---

## 🛡 Error Handling

- All user input (name, amount, category, date) is validated before being
  accepted, with clear error dialogs for invalid input.
- Malformed rows in the CSV file are skipped (and logged) instead of crashing
  the app, so a hand-edited or corrupted CSV won't take down the program.
- Any unexpected runtime error is caught at the top level, shown to the user
  in a friendly dialog, and logged with a full traceback to `logs/error.log`
  for debugging.

---

## 🔧 Possible Extensions

Ideas for taking this further (great for a portfolio changelog):
- Export monthly summaries to PDF
- Add a pie/bar chart for the summary window (e.g. with `matplotlib`)
- Multi-currency support
- Recurring expenses / budgets with alerts
- SQLite backend as an alternative to CSV

---

## 📜 License

Licensed under the [MIT License](LICENSE) — free to use, modify, and share.
# expense-tracker
