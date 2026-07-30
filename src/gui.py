"""
gui.py
------
Tkinter front-end for the Personal Expense Tracker.

This module ONLY handles presentation: building widgets, wiring button
clicks to ExpenseManager methods, and showing dialogs/messages. All
business logic (CSV I/O, search, filter, totals) lives in
expense_manager.py, and input validation lives in utils.py.
"""

import logging
import tkinter as tk
from tkinter import ttk, messagebox

from src.expense import Expense
from src.expense_manager import ExpenseManager
from src.utils import validate_date, validate_amount, validate_text, today_str, ValidationError

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------- #
# Colour palette / fonts - defined once so the whole UI stays consistent
# ---------------------------------------------------------------------- #
BG_COLOR = "#1e1f26"
CARD_COLOR = "#282a36"
ACCENT_COLOR = "#7c5cff"
ACCENT_HOVER = "#6a4ce0"
TEXT_COLOR = "#f5f5f7"
MUTED_TEXT = "#a0a0ab"
SUCCESS_COLOR = "#4caf7d"
DANGER_COLOR = "#e5534b"

FONT_FAMILY = "Segoe UI"
TITLE_FONT = (FONT_FAMILY, 18, "bold")
LABEL_FONT = (FONT_FAMILY, 10)
ENTRY_FONT = (FONT_FAMILY, 11)
BUTTON_FONT = (FONT_FAMILY, 10, "bold")
TOTAL_FONT = (FONT_FAMILY, 16, "bold")


class ExpenseTrackerApp:
    """Main application window for the Personal Expense Tracker."""

    def __init__(self, root: tk.Tk, csv_path: str):
        self.root = root
        self.manager = ExpenseManager(csv_path)

        self.root.title("💰 Personal Expense Tracker")
        self.root.geometry("880x680")
        self.root.minsize(760, 600)
        self.root.configure(bg=BG_COLOR)

        self._configure_styles()
        self._build_header()
        self._build_input_form()
        self._build_action_buttons()
        self._build_table()
        self._build_footer()

        self.refresh_table()

        # Save on window close too, just in case.
        self.root.protocol("WM_DELETE_WINDOW", self.on_exit)

    # ------------------------------------------------------------------ #
    # Style setup
    # ------------------------------------------------------------------ #
    def _configure_styles(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass  # fall back to default theme if 'clam' unavailable

        style.configure(
            "Treeview",
            background=CARD_COLOR,
            fieldbackground=CARD_COLOR,
            foreground=TEXT_COLOR,
            rowheight=28,
            font=(FONT_FAMILY, 10),
            borderwidth=0,
        )
        style.configure(
            "Treeview.Heading",
            background=BG_COLOR,
            foreground=ACCENT_COLOR,
            font=(FONT_FAMILY, 10, "bold"),
            borderwidth=0,
        )
        style.map("Treeview", background=[("selected", ACCENT_COLOR)])

    # ------------------------------------------------------------------ #
    # Header
    # ------------------------------------------------------------------ #
    def _build_header(self):
        header = tk.Frame(self.root, bg=BG_COLOR)
        header.pack(fill="x", padx=24, pady=(20, 10))

        tk.Label(
            header, text="💰 Personal Expense Tracker",
            font=TITLE_FONT, bg=BG_COLOR, fg=TEXT_COLOR,
        ).pack(side="left")

        self.count_label = tk.Label(
            header, text="", font=LABEL_FONT, bg=BG_COLOR, fg=MUTED_TEXT,
        )
        self.count_label.pack(side="right")

    # ------------------------------------------------------------------ #
    # Input form (Name / Amount / Category / Date + Add button)
    # ------------------------------------------------------------------ #
    def _build_input_form(self):
        card = tk.Frame(self.root, bg=CARD_COLOR)
        card.pack(fill="x", padx=24, pady=(0, 14))

        form = tk.Frame(card, bg=CARD_COLOR)
        form.pack(fill="x", padx=18, pady=16)
        for col in range(4):
            form.columnconfigure(col, weight=1)

        self.name_var = tk.StringVar()
        self.amount_var = tk.StringVar()
        self.category_var = tk.StringVar()
        self.date_var = tk.StringVar(value=today_str())

        self._add_field(form, "Expense Name", self.name_var, col=0)
        self._add_field(form, "Amount (₹)", self.amount_var, col=1)
        self._add_field(form, "Category", self.category_var, col=2)
        self._add_field(form, "Date (DD-MM-YYYY)", self.date_var, col=3)

        add_btn = tk.Button(
            card, text="➕  Add Expense", font=BUTTON_FONT,
            bg=ACCENT_COLOR, fg="white", activebackground=ACCENT_HOVER,
            activeforeground="white", relief="flat", cursor="hand2",
            padx=18, pady=8, command=self.add_expense,
        )
        add_btn.pack(pady=(0, 16))

    def _add_field(self, parent, label_text, var, col):
        frame = tk.Frame(parent, bg=CARD_COLOR)
        frame.grid(row=0, column=col, sticky="ew", padx=8)

        tk.Label(
            frame, text=label_text, font=LABEL_FONT, bg=CARD_COLOR, fg=MUTED_TEXT,
        ).pack(anchor="w")

        entry = tk.Entry(
            frame, textvariable=var, font=ENTRY_FONT,
            bg="#33353f", fg=TEXT_COLOR, insertbackground=TEXT_COLOR,
            relief="flat",
        )
        entry.pack(fill="x", ipady=6, pady=(4, 0))

    # ------------------------------------------------------------------ #
    # Action buttons row (View / Search / Delete / Filter / Summary)
    # ------------------------------------------------------------------ #
    def _build_action_buttons(self):
        bar = tk.Frame(self.root, bg=BG_COLOR)
        bar.pack(fill="x", padx=24, pady=(0, 10))

        buttons = [
            ("📋 View All", self.view_all, ACCENT_COLOR),
            ("🔍 Search", self.open_search_dialog, ACCENT_COLOR),
            ("🗑 Delete Selected", self.delete_selected, DANGER_COLOR),
            ("📅 Filter by Date", self.open_filter_dialog, ACCENT_COLOR),
            ("📈 Summary", self.open_summary_window, ACCENT_COLOR),
        ]
        for text, cmd, color in buttons:
            tk.Button(
                bar, text=text, font=BUTTON_FONT, bg=color, fg="white",
                activebackground=ACCENT_HOVER, activeforeground="white",
                relief="flat", cursor="hand2", padx=12, pady=6, command=cmd,
            ).pack(side="left", padx=(0, 8))

    # ------------------------------------------------------------------ #
    # Table
    # ------------------------------------------------------------------ #
    def _build_table(self):
        table_frame = tk.Frame(self.root, bg=BG_COLOR)
        table_frame.pack(fill="both", expand=True, padx=24, pady=(0, 10))

        columns = ("date", "category", "expense", "amount")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")

        headings = {"date": "Date", "category": "Category", "expense": "Expense", "amount": "Amount (₹)"}
        widths = {"date": 110, "category": 140, "expense": 260, "amount": 120}
        for col in columns:
            self.tree.heading(col, text=headings[col])
            self.tree.column(col, width=widths[col], anchor="w")
        self.tree.column("amount", anchor="e")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    # ------------------------------------------------------------------ #
    # Footer (Total + Exit)
    # ------------------------------------------------------------------ #
    def _build_footer(self):
        footer = tk.Frame(self.root, bg=CARD_COLOR)
        footer.pack(fill="x", padx=24, pady=(0, 20))

        inner = tk.Frame(footer, bg=CARD_COLOR)
        inner.pack(fill="x", padx=18, pady=14)

        tk.Label(
            inner, text="Total Expense", font=LABEL_FONT, bg=CARD_COLOR, fg=MUTED_TEXT,
        ).pack(side="left")

        self.total_label = tk.Label(
            inner, text="₹0.00", font=TOTAL_FONT, bg=CARD_COLOR, fg=SUCCESS_COLOR,
        )
        self.total_label.pack(side="left", padx=(10, 0))

        tk.Button(
            inner, text="🚪 Exit", font=BUTTON_FONT, bg=DANGER_COLOR, fg="white",
            activebackground="#c9453d", activeforeground="white",
            relief="flat", cursor="hand2", padx=16, pady=6, command=self.on_exit,
        ).pack(side="right")

    # ------------------------------------------------------------------ #
    # Table helpers
    # ------------------------------------------------------------------ #
    def _populate_table(self, expenses):
        self.tree.delete(*self.tree.get_children())
        for i, e in enumerate(expenses):
            self.tree.insert("", "end", iid=str(i), values=(e.date, e.category, e.name, f"{e.amount:,.2f}"))

    def refresh_table(self):
        """Reload the table from the manager's full expense list and update totals."""
        expenses = self.manager.get_all()
        self._populate_table(expenses)
        self._update_totals(expenses)

    def _update_totals(self, expenses=None):
        if expenses is None:
            expenses = self.manager.get_all()
        total = sum(e.amount for e in expenses)
        self.total_label.config(text=f"₹{total:,.2f}")
        self.count_label.config(text=f"{len(self.manager.get_all())} expense(s) recorded")

    # ------------------------------------------------------------------ #
    # Button callbacks
    # ------------------------------------------------------------------ #
    def add_expense(self):
        """Validate form input and add a new expense."""
        try:
            name = validate_text(self.name_var.get(), "Expense Name")
            category = validate_text(self.category_var.get(), "Category")
            amount = validate_amount(self.amount_var.get())
            date = validate_date(self.date_var.get())
        except ValidationError as e:
            messagebox.showerror("Invalid Input", str(e))
            return

        try:
            expense = Expense(date=date, category=category, name=name, amount=amount)
            self.manager.add_expense(expense)
        except OSError as e:
            messagebox.showerror("File Error", f"Could not save expense:\n{e}")
            return
        except Exception as e:  # noqa: BLE001 - guard against any unexpected error
            logger.exception("Unexpected error while adding expense")
            messagebox.showerror("Unexpected Error", str(e))
            return

        self.refresh_table()
        messagebox.showinfo("Success", f"Added: {name} (₹{amount:,.2f})")

        # Clear name/amount for the next entry, keep category/date for convenience
        self.name_var.set("")
        self.amount_var.set("")

    def view_all(self):
        """Reset table to show every expense (undo any search/filter view)."""
        self.refresh_table()

    def delete_selected(self):
        """Delete whichever row is currently selected in the table."""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a row in the table to delete.")
            return

        # Map the visible row back to the manager's full list by matching values,
        # since the table may currently show a filtered/search subset.
        item = self.tree.item(selection[0])
        date, category, name, amount_str = item["values"]

        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Delete this expense?\n\n{date} | {category} | {name} | ₹{amount_str}",
        )
        if not confirm:
            return

        try:
            index = self._find_expense_index(date, category, name, amount_str)
            if index is None:
                raise IndexError("Could not locate the matching expense record.")
            self.manager.delete_expense(index)
        except (IndexError, OSError) as e:
            messagebox.showerror("Delete Failed", str(e))
            return

        self.refresh_table()

    def _find_expense_index(self, date, category, name, amount_str):
        """Find the index in the manager's full list matching a displayed row."""
        target_amount = float(str(amount_str).replace(",", ""))
        for i, e in enumerate(self.manager.get_all()):
            if (e.date == date and e.category == category and e.name == name
                    and abs(e.amount - target_amount) < 0.005):
                return i
        return None

    # ------------------------------------------------------------------ #
    # Search dialog
    # ------------------------------------------------------------------ #
    def open_search_dialog(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Search Expenses")
        dialog.geometry("360x150")
        dialog.configure(bg=CARD_COLOR)
        dialog.transient(self.root)
        dialog.grab_set()

        tk.Label(
            dialog, text="Search by name or category:", font=LABEL_FONT,
            bg=CARD_COLOR, fg=TEXT_COLOR,
        ).pack(pady=(20, 6))

        search_var = tk.StringVar()
        entry = tk.Entry(dialog, textvariable=search_var, font=ENTRY_FONT, width=30)
        entry.pack(pady=4, ipady=4)
        entry.focus()

        def do_search():
            keyword = search_var.get()
            results = self.manager.search(keyword)
            if not results:
                messagebox.showinfo("No Results", f"No expenses matched '{keyword}'.")
            self._populate_table(results)
            self._update_totals(results)
            dialog.destroy()

        tk.Button(
            dialog, text="Search", font=BUTTON_FONT, bg=ACCENT_COLOR, fg="white",
            relief="flat", padx=14, pady=6, command=do_search,
        ).pack(pady=14)

        dialog.bind("<Return>", lambda _event: do_search())

    # ------------------------------------------------------------------ #
    # Filter by date dialog
    # ------------------------------------------------------------------ #
    def open_filter_dialog(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Filter by Date")
        dialog.geometry("380x220")
        dialog.configure(bg=CARD_COLOR)
        dialog.transient(self.root)
        dialog.grab_set()

        tk.Label(
            dialog, text="From date (DD-MM-YYYY):", font=LABEL_FONT,
            bg=CARD_COLOR, fg=TEXT_COLOR,
        ).pack(pady=(20, 4))
        start_var = tk.StringVar(value=today_str())
        tk.Entry(dialog, textvariable=start_var, font=ENTRY_FONT, width=20).pack(ipady=4)

        tk.Label(
            dialog, text="To date (leave same as above for a single day):",
            font=LABEL_FONT, bg=CARD_COLOR, fg=TEXT_COLOR,
        ).pack(pady=(14, 4))
        end_var = tk.StringVar(value=today_str())
        tk.Entry(dialog, textvariable=end_var, font=ENTRY_FONT, width=20).pack(ipady=4)

        def do_filter():
            try:
                start = validate_date(start_var.get())
                end = validate_date(end_var.get())
                results = self.manager.filter_by_date_range(start, end)
            except ValidationError as e:
                messagebox.showerror("Invalid Date", str(e))
                return

            if not results:
                messagebox.showinfo("No Results", "No expenses found in that date range.")
            self._populate_table(results)
            self._update_totals(results)
            dialog.destroy()

        tk.Button(
            dialog, text="Apply Filter", font=BUTTON_FONT, bg=ACCENT_COLOR,
            fg="white", relief="flat", padx=14, pady=6, command=do_filter,
        ).pack(pady=18)

    # ------------------------------------------------------------------ #
    # Summary window
    # ------------------------------------------------------------------ #
    def open_summary_window(self):
        expenses = self.manager.get_all()
        if not expenses:
            messagebox.showinfo("Summary", "No expenses recorded yet.")
            return

        totals_by_category = self.manager.total_by_category()
        grand_total = self.manager.total()

        win = tk.Toplevel(self.root)
        win.title("📈 Expense Summary")
        win.geometry("400x420")
        win.configure(bg=BG_COLOR)
        win.transient(self.root)

        tk.Label(
            win, text="Expense Summary", font=TITLE_FONT, bg=BG_COLOR, fg=TEXT_COLOR,
        ).pack(pady=(20, 10))

        tk.Label(
            win, text=f"Total Records: {len(expenses)}", font=LABEL_FONT,
            bg=BG_COLOR, fg=MUTED_TEXT,
        ).pack()

        tree = ttk.Treeview(win, columns=("category", "amount", "pct"), show="headings", height=10)
        tree.heading("category", text="Category")
        tree.heading("amount", text="Amount (₹)")
        tree.heading("pct", text="% of Total")
        tree.column("category", width=140)
        tree.column("amount", width=110, anchor="e")
        tree.column("pct", width=90, anchor="e")
        tree.pack(padx=20, pady=14, fill="both", expand=True)

        for category, amount in totals_by_category.items():
            pct = (amount / grand_total * 100) if grand_total else 0
            tree.insert("", "end", values=(category, f"{amount:,.2f}", f"{pct:.1f}%"))

        tk.Label(
            win, text=f"Grand Total: ₹{grand_total:,.2f}", font=TOTAL_FONT,
            bg=BG_COLOR, fg=SUCCESS_COLOR,
        ).pack(pady=(4, 20))

    # ------------------------------------------------------------------ #
    # Exit
    # ------------------------------------------------------------------ #
    def on_exit(self):
        try:
            self.manager.save_to_csv()
        except OSError as e:
            messagebox.showerror("Save Failed", f"Could not save data on exit:\n{e}")
        self.root.destroy()
