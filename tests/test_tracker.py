from datetime import date

import pytest

import database
from services import (filter_expenses, money_to_paise, summarize_month,
                      validate_expense, validate_month, validate_savings_goal)


@pytest.fixture
def db_path(tmp_path):
    path = tmp_path / "test_expenses.db"
    database.initialize_database(path)
    return path


def sample_data(db_path):
    database.set_budget("2026-12", 2_000_000, db_path)
    for day, category, amount in [(1,"Food",4500),(3,"Shopping",3500),(5,"Transport",2500),(7,"Other",2000)]:
        database.add_expense(validate_expense(f"2026-12-{day:02d}", amount, category), db_path)


def test_money_validation():
    assert money_to_paise("12.34") == 1234
    assert money_to_paise("0", allow_zero=True) == 0
    for value in ("0", "-1", "abc", "1.999"):
        with pytest.raises(ValueError):
            money_to_paise(value)


def test_expense_validation_and_month():
    assert validate_expense("2026-12-01", "1.25", "Food")["amount_paise"] == 125
    for args in [("2026-02-30", 10, "Food"), ("2026-12-01", 0, "Food"), ("2026-12-01", 10, "Invalid")]:
        with pytest.raises(ValueError):
            validate_expense(*args)
    with pytest.raises(ValueError):
        validate_month("2026-13")


def test_database_crud_and_sample_calculation(db_path):
    sample_data(db_path)
    items = database.list_expenses(db_path)
    result = summarize_month(items, "2026-12", database.get_budget("2026-12", db_path))
    assert result["total_paise"] == 1_250_000
    assert result["remaining_paise"] == 750_000
    assert len(filter_expenses(items, category="Food")) == 1
    food = next(item for item in items if item["category"] == "Food")
    assert food["amount_paise"] == 450_000
    changed = validate_expense("2026-12-02", "5000", "Food", "updated")
    assert database.update_expense(food["id"], changed, db_path)
    assert database.get_expense(food["id"], db_path)["description"] == "updated"
    assert database.delete_expense(food["id"], db_path)
    assert database.get_expense(food["id"], db_path) is None


def test_filter_dates_and_csv_shape(db_path):
    sample_data(db_path)
    filtered = filter_expenses(database.list_expenses(db_path), date(2026,12,3), date(2026,12,5), "Shopping")
    assert [row["category"] for row in filtered] == ["Shopping"]
    from services import expenses_frame
    csv = expenses_frame(filtered).to_csv(index=False)
    lines = csv.splitlines()
    assert lines[0] == "id,date,category,amount_inr,description"
    assert len(lines) == 2
    assert ",Shopping,3500.0," in lines[1]


def test_budget_upsert_and_overspending(db_path):
    database.set_budget("2026-12", 100, db_path)
    database.set_budget("2026-12", 50, db_path)
    assert database.get_budget("2026-12", db_path) == 50
    result = summarize_month([{"date":"2026-12-02", "amount_paise":100}], "2026-12", 50)
    assert result["overspent"] and result["remaining_paise"] == -50


def test_data_persists_after_reopening_database(db_path):
    database.add_expense(validate_expense("2026-12-01", "42.50", "Food"), db_path)
    database.set_budget("2026-12", 10000, db_path)

    # Each database function opens a fresh connection, like a restarted app.
    assert database.list_expenses(db_path)[0]["amount_paise"] == 4250
    assert database.get_budget("2026-12", db_path) == 10000


def test_empty_month_has_zero_spending_and_no_budget(db_path):
    summary = summarize_month([], "2026-11", None)
    assert summary["total_paise"] == 0
    assert summary["budget_paise"] is None
    assert summary["remaining_paise"] is None
    assert not summary["overspent"]


def test_savings_goal_validation_and_crud(db_path):
    goal = validate_savings_goal("Emergency fund", "10000", "2500", "2027-06-01")
    assert goal == {"name": "Emergency fund", "target_paise": 1_000_000,
                    "saved_paise": 250_000, "target_date": "2027-06-01"}
    goal_id = database.add_savings_goal(goal, db_path)
    assert database.list_savings_goals(db_path)[0]["name"] == "Emergency fund"
    assert database.update_savings_goal(goal_id, 500_000, db_path)
    assert database.list_savings_goals(db_path)[0]["saved_paise"] == 500_000
    assert database.delete_savings_goal(goal_id, db_path)
    assert database.list_savings_goals(db_path) == []
    with pytest.raises(ValueError):
        validate_savings_goal("Over target", "100", "101")
