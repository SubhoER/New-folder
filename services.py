"""Validation, money conversion, filtering, and report calculations."""
from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import pandas as pd

CATEGORIES = ["Food", "Transport", "Shopping", "Bills", "Entertainment", "Other"]


def money_to_paise(value: object, *, allow_zero: bool = False) -> int:
    """Convert rupees to integer paise without floating point arithmetic."""
    try:
        amount = Decimal(str(value).strip())
    except (InvalidOperation, ValueError, AttributeError):
        raise ValueError("Enter a valid amount in rupees.") from None
    if not amount.is_finite() or amount < 0 or (amount == 0 and not allow_zero):
        qualifier = "zero or greater" if allow_zero else "greater than zero"
        raise ValueError(f"Amount must be {qualifier}.")
    if amount.as_tuple().exponent < -2:
        raise ValueError("Amount can have at most two decimal places.")
    return int((amount * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def validate_month(month: str) -> str:
    try:
        parsed = date.fromisoformat(month + "-01")
    except (ValueError, TypeError):
        raise ValueError("Choose a valid calendar month.") from None
    if parsed.strftime("%Y-%m") != month:
        raise ValueError("Choose a valid calendar month.")
    return month


def validate_expense(expense_date: object, amount: object, category: str, description: str = "") -> dict:
    try:
        parsed_date = date.fromisoformat(str(expense_date))
    except (ValueError, TypeError):
        raise ValueError("Enter a valid expense date.") from None
    if parsed_date.isoformat() != str(expense_date):
        raise ValueError("Enter a valid expense date.")
    if category not in CATEGORIES:
        raise ValueError("Choose one of the available categories.")
    return {"date": parsed_date.isoformat(), "amount_paise": money_to_paise(amount),
            "category": category, "description": str(description).strip()}


def validate_savings_goal(name: object, target: object, saved: object = 0,
                          target_date: object | None = None) -> dict:
    clean_name = str(name).strip()
    if not clean_name or len(clean_name) > 80:
        raise ValueError("Give your savings goal a name between 1 and 80 characters.")
    target_paise = money_to_paise(target)
    saved_paise = money_to_paise(saved, allow_zero=True)
    if saved_paise > target_paise:
        raise ValueError("Saved amount cannot be greater than the goal target.")
    if target_date is not None and str(target_date):
        try:
            parsed = date.fromisoformat(str(target_date))
        except (ValueError, TypeError):
            raise ValueError("Choose a valid target date.") from None
        clean_date = parsed.isoformat()
    else:
        clean_date = None
    return {"name": clean_name, "target_paise": target_paise,
            "saved_paise": saved_paise, "target_date": clean_date}


def filter_expenses(expenses: list[dict], start_date: date | None = None,
                    end_date: date | None = None, category: str | None = None) -> list[dict]:
    result = []
    for item in expenses:
        item_date = date.fromisoformat(item["date"])
        if start_date and item_date < start_date:
            continue
        if end_date and item_date > end_date:
            continue
        if category and category != "All categories" and item["category"] != category:
            continue
        result.append(item)
    return result


def summarize_month(expenses: list[dict], month: str, budget_paise: int | None) -> dict[str, int | None | bool]:
    validate_month(month)
    month_items = [item for item in expenses if item["date"].startswith(month)]
    total = sum(int(item["amount_paise"]) for item in month_items)
    remaining = budget_paise - total if budget_paise is not None else None
    return {"total_paise": total, "budget_paise": budget_paise, "remaining_paise": remaining,
            "overspent": remaining is not None and remaining < 0, "expense_count": len(month_items)}


def expenses_frame(expenses: list[dict]) -> pd.DataFrame:
    """Create a display/export dataframe with rupee amounts and stable headers."""
    columns = ["id", "date", "category", "amount_inr", "description"]
    frame = pd.DataFrame(expenses)
    if frame.empty:
        return pd.DataFrame(columns=columns)
    frame["amount_inr"] = frame["amount_paise"].astype("int64") / 100
    return frame[columns]
