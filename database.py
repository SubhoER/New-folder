"""SQLite persistence for expenses and monthly budgets."""
from pathlib import Path
import sqlite3
from contextlib import contextmanager
from typing import Any

DEFAULT_DB_PATH = Path(__file__).resolve().parent / "expenses.db"


def connect(db_path: str | Path = DEFAULT_DB_PATH) -> sqlite3.Connection:
    """Open a database connection; callers may pass a temporary test path."""
    connection = sqlite3.connect(str(db_path))
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


@contextmanager
def database_connection(db_path: str | Path = DEFAULT_DB_PATH):
    """Open a connection and always commit or roll back, then close it."""
    connection = connect(db_path)
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize_database(db_path: str | Path = DEFAULT_DB_PATH) -> None:
    """Create the schema if this is the first application run."""
    with database_connection(db_path) as connection:
        connection.executescript("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                amount_paise INTEGER NOT NULL CHECK (amount_paise > 0),
                category TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT ''
            );
            CREATE INDEX IF NOT EXISTS idx_expenses_date ON expenses(date);
            CREATE TABLE IF NOT EXISTS monthly_budgets (
                month TEXT PRIMARY KEY,
                amount_paise INTEGER NOT NULL CHECK (amount_paise >= 0)
            );
            CREATE TABLE IF NOT EXISTS savings_goals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                target_paise INTEGER NOT NULL CHECK (target_paise > 0),
                saved_paise INTEGER NOT NULL DEFAULT 0 CHECK (saved_paise >= 0),
                target_date TEXT
            );
        """)


def add_expense(expense: dict[str, Any], db_path: str | Path = DEFAULT_DB_PATH) -> int:
    with database_connection(db_path) as connection:
        cursor = connection.execute(
            "INSERT INTO expenses (date, amount_paise, category, description) VALUES (?, ?, ?, ?)",
            (expense["date"], expense["amount_paise"], expense["category"], expense.get("description", "")),
        )
        return int(cursor.lastrowid)


def update_expense(expense_id: int, expense: dict[str, Any], db_path: str | Path = DEFAULT_DB_PATH) -> bool:
    with database_connection(db_path) as connection:
        cursor = connection.execute(
            "UPDATE expenses SET date = ?, amount_paise = ?, category = ?, description = ? WHERE id = ?",
            (expense["date"], expense["amount_paise"], expense["category"], expense.get("description", ""), expense_id),
        )
        return cursor.rowcount > 0


def delete_expense(expense_id: int, db_path: str | Path = DEFAULT_DB_PATH) -> bool:
    with database_connection(db_path) as connection:
        cursor = connection.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        return cursor.rowcount > 0


def get_expense(expense_id: int, db_path: str | Path = DEFAULT_DB_PATH) -> dict[str, Any] | None:
    with database_connection(db_path) as connection:
        row = connection.execute("SELECT * FROM expenses WHERE id = ?", (expense_id,)).fetchone()
        return dict(row) if row else None


def list_expenses(db_path: str | Path = DEFAULT_DB_PATH) -> list[dict[str, Any]]:
    with database_connection(db_path) as connection:
        rows = connection.execute("SELECT * FROM expenses ORDER BY date DESC, id DESC").fetchall()
        return [dict(row) for row in rows]


def set_budget(month: str, amount_paise: int, db_path: str | Path = DEFAULT_DB_PATH) -> None:
    with database_connection(db_path) as connection:
        connection.execute(
            "INSERT INTO monthly_budgets (month, amount_paise) VALUES (?, ?) "
            "ON CONFLICT(month) DO UPDATE SET amount_paise = excluded.amount_paise",
            (month, amount_paise),
        )


def get_budget(month: str, db_path: str | Path = DEFAULT_DB_PATH) -> int | None:
    with database_connection(db_path) as connection:
        row = connection.execute("SELECT amount_paise FROM monthly_budgets WHERE month = ?", (month,)).fetchone()
        return int(row[0]) if row else None


def add_savings_goal(goal: dict[str, Any], db_path: str | Path = DEFAULT_DB_PATH) -> int:
    with database_connection(db_path) as connection:
        cursor = connection.execute(
            "INSERT INTO savings_goals (name, target_paise, saved_paise, target_date) VALUES (?, ?, ?, ?)",
            (goal["name"], goal["target_paise"], goal.get("saved_paise", 0), goal.get("target_date")),
        )
        return int(cursor.lastrowid)


def list_savings_goals(db_path: str | Path = DEFAULT_DB_PATH) -> list[dict[str, Any]]:
    with database_connection(db_path) as connection:
        rows = connection.execute("SELECT * FROM savings_goals ORDER BY id DESC").fetchall()
        return [dict(row) for row in rows]


def update_savings_goal(goal_id: int, saved_paise: int, db_path: str | Path = DEFAULT_DB_PATH) -> bool:
    with database_connection(db_path) as connection:
        cursor = connection.execute(
            "UPDATE savings_goals SET saved_paise = ? WHERE id = ?", (saved_paise, goal_id)
        )
        return cursor.rowcount > 0


def delete_savings_goal(goal_id: int, db_path: str | Path = DEFAULT_DB_PATH) -> bool:
    with database_connection(db_path) as connection:
        cursor = connection.execute("DELETE FROM savings_goals WHERE id = ?", (goal_id,))
        return cursor.rowcount > 0
