# Finora — Personal Expense Tracker

A local, single-user expense tracker built with Streamlit, Python, SQLite, Pandas, and Plotly. It records rupee amounts as integer paise in SQLite, so stored money does not accumulate floating-point rounding errors.

## Project layout

```text
personal-expense-tracker/
├── app.py                 # Streamlit pages and visual layout
├── database.py            # SQLite schema and parameterized persistence
├── services.py            # Validation, money conversion, filters, calculations
├── expenses.db            # Created automatically on first launch
├── requirements.txt
├── README.md
└── tests/
    └── test_tracker.py
```

## Install and run

Python 3.10 or newer is recommended.

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run app.py
```

The app opens in your browser. All data is stored in `expenses.db` beside `app.py`; it remains there when the app restarts. Back up that file to preserve or move your records.

## Use the application

- **Dashboard:** select a month to see its spending, budget, remaining amount, category breakdown, and daily spending chart.
- **Add expense:** enter a date, positive amount, category, and optional description.
- **Transactions:** filter by date and category, edit or confirm deletion, and download the filtered rows as CSV.
- **Monthly budget:** select a month and save or update its budget. Zero is permitted; negative budgets are rejected.

To reproduce the December 2026 example, set that month's budget to ₹20,000 and enter Food ₹4,500 on Dec 1, Shopping ₹3,500 on Dec 3, Transport ₹2,500 on Dec 5, and Other ₹2,000 on Dec 7. The dashboard should show ₹12,500 spent and ₹7,500 remaining. Filtering transactions to Food should show one ₹4,500 expense.

## Run tests

```bash
python -m pytest -q
```

Tests use a temporary SQLite database and do not read or modify the app's `expenses.db`.

## How it is organized

`app.py` handles Streamlit widgets and user feedback. It calls `services.py` to validate user input, convert rupees into paise, filter records, and calculate monthly totals. `database.py` owns SQLite setup and CRUD operations; SQL values are passed through placeholders. Tests exercise these layers with temporary databases. This separation keeps the interface readable and makes core behavior testable without launching a browser.

## What each file does

- `app.py` builds the four screens and connects button actions to the other layers.
- `database.py` creates the SQLite tables and contains the functions that read, add, update, and delete expenses and budgets.
- `services.py` contains the rules that do not depend on the screen or database: input validation, rupee-to-paise conversion, filtering, monthly totals, and table/CSV formatting.
- `tests/test_tracker.py` checks validation, calculations, filtering, CSV output, persistence, and database operations against a temporary database.
- `requirements.txt` lists the Python packages needed to run the app and tests.
- `README.md` is this setup and learning guide. `expenses.db` is created automatically at first run and contains your local data.

## Important functions in plain language

- `initialize_database()` creates the two tables if they do not exist yet. Running it again is safe; existing data is kept.
- `validate_expense()` checks the date and category and asks `money_to_paise()` to convert a positive rupee amount into integer paise. For example, ₹12.34 becomes `1234` paise.
- `add_expense()`, `update_expense()`, `delete_expense()`, and `list_expenses()` are the basic database operations. They use `?` placeholders so user-entered values are treated as data, not SQL instructions.
- `filter_expenses()` applies the chosen date and category limits to the transaction list. The app uses that same filtered list for the table, edit/delete selection, and CSV download.
- `summarize_month()` totals only records whose date belongs to the selected `YYYY-MM` month and compares that total with the selected month's budget.
- `expenses_frame()` changes stored paise values back into rupees for the table and CSV file.

## Company requirement checklist

| Requirement | Implementation |
| --- | --- |
| Add, view, edit, and delete expenses | Add form and transaction controls in `app.py`; persistence functions in `database.py`; deletion asks for confirmation. |
| Validate positive amounts, dates, and categories | `validate_expense()` and `money_to_paise()` in `services.py`; SQLite also enforces positive stored expense values. |
| Date and category filters, with reset | Transaction filters and a one-click “Clear filters” button in `app.py`. |
| Per-month budgets and updates | `monthly_budgets` table and `set_budget()` upsert in `database.py`; month format is checked in `services.py`. |
| Monthly dashboard and overspending | `summarize_month()` and dashboard metrics/messages in `app.py`. Missing budgets and empty months have explicit states. |
| Month-specific category and time charts | Plotly charts in `app.py` use only expenses from the dashboard month. |
| Filtered CSV export with headers | The download is built from the filtered transaction list and includes column names. |
| Persistent local storage and parameterized SQL | `expenses.db`, `initialize_database()`, and `?` SQL parameters in `database.py`. |
| Automated tests with a temporary database | `tests/test_tracker.py`; run with `python -m pytest -q`. |

The December 2026 sample can be entered from the interface using the values above. The test suite also checks its expected ₹12,500 total, ₹20,000 budget, ₹7,500 remaining, and one matching Food transaction.
