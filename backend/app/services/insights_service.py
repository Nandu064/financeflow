"""
Insight Engine — standalone Python module.
Takes user_id and month as inputs.
Runs pattern checks, returns list of insight objects.
Never touches the GraphQL layer.
"""
from datetime import date, datetime
from decimal import Decimal
from typing import Any
from sqlalchemy.orm import Session
from app.models.transaction import Transaction, TransactionType
from app.models.recurring_payment import RecurringPayment
from app.models.category import Category

import uuid as _uuid

InsightObject = dict[str, Any]


def _to_uuid(user_id: str):
    try:
        return _uuid.UUID(user_id)
    except ValueError:
        return user_id


def _safe_pct_change(current: Decimal, previous: Decimal) -> float:
    if previous == 0:
        return 0.0
    return float(((current - previous) / previous) * 100)


def check_spend_vs_last_month(db: Session, user_id: str, month_year: str) -> list[InsightObject]:
    user_id = _to_uuid(user_id)  # type: ignore
    """Flag categories where spend increased >20% vs prior month."""
    year, month = int(month_year[:4]), int(month_year[5:7])
    if month == 1:
        prev_year, prev_month = year - 1, 12
    else:
        prev_year, prev_month = year, month - 1
    prev_month_year = f"{prev_year:04d}-{prev_month:02d}"

    def get_category_totals(my: str) -> dict[str, Decimal]:
        y, m = int(my[:4]), int(my[5:7])
        txns = (
            db.query(Transaction)
            .filter(
                Transaction.user_id == user_id,
                Transaction.type == TransactionType.expense,
                Transaction.is_void.is_(False),
            )
            .all()
        )
        totals: dict[str, Decimal] = {}
        for t in txns:
            if t.date.year == y and t.date.month == m and t.category_id:
                cat_id = str(t.category_id)
                totals[cat_id] = totals.get(cat_id, Decimal("0")) + t.amount
        return totals

    current_totals = get_category_totals(month_year)
    prev_totals = get_category_totals(prev_month_year)

    # Build a category name lookup
    cat_names: dict[str, str] = {
        str(c.id): c.name
        for c in db.query(Category).all()
    }

    insights: list[InsightObject] = []
    for cat_id, current_amt in current_totals.items():
        prev_amt = prev_totals.get(cat_id, Decimal("0"))
        delta_pct = _safe_pct_change(current_amt, prev_amt)
        if delta_pct > 20 and prev_amt > 0:
            cat_name = cat_names.get(cat_id, "Unknown category")
            insights.append({
                "type": "spend_increase",
                "severity": "warning" if delta_pct < 50 else "danger",
                "message": f"{cat_name} spending increased {delta_pct:.0f}% vs last month (${prev_amt:.0f} → ${current_amt:.0f}).",
                "supporting_data": {
                    "category_id": cat_id,
                    "category_name": cat_name,
                    "delta_pct": round(delta_pct, 1),
                    "current": float(current_amt),
                    "previous": float(prev_amt),
                },
            })
    return insights


def check_burn_rate_forecast(db: Session, user_id: str, month_year: str) -> list[InsightObject]:
    user_id = _to_uuid(user_id)  # type: ignore
    """Forecast end-of-month balance based on current burn rate.
    For past months: show actual overspend (no projection needed).
    For current month: project forward using daily burn rate.
    """
    year, month = int(month_year[:4]), int(month_year[5:7])
    today = date.today()
    import calendar
    days_in_month = calendar.monthrange(year, month)[1]

    is_current_month = (year == today.year and month == today.month)
    is_past_month = (year < today.year) or (year == today.year and month < today.month)

    txns = (
        db.query(Transaction)
        .filter(
            Transaction.user_id == user_id,
            Transaction.is_void.is_(False),
        )
        .all()
    )

    income = sum(t.amount for t in txns if t.date.year == year and t.date.month == month and t.type == TransactionType.income)
    spent = sum(t.amount for t in txns if t.date.year == year and t.date.month == month and t.type == TransactionType.expense)

    if income == 0:
        return []

    if is_past_month:
        # Month is over — show actual result, no projection
        actual_balance = float(income) - float(spent)
        if actual_balance < 0:
            return [{
                "type": "cashflow_risk",
                "severity": "danger",
                "message": f"You overspent by ${abs(actual_balance):.0f} this month (spent ${float(spent):.0f} on ${float(income):.0f} income).",
                "supporting_data": {
                    "income": float(income),
                    "spent": float(spent),
                    "actual_balance": round(actual_balance, 2),
                },
            }]
        return []

    if is_current_month:
        days_elapsed = today.day
        if days_elapsed == 0:
            return []
        daily_burn = float(spent) / days_elapsed
        projected_spend = daily_burn * days_in_month
        projected_balance = float(income) - projected_spend

        if projected_balance < 0:
            days_until_zero = float(income) / daily_burn if daily_burn > 0 else days_in_month
            return [{
                "type": "cashflow_risk",
                "severity": "danger",
                "message": f"At your current burn rate, you may run out of funds ~{max(0, int(days_until_zero))} days into the month.",
                "supporting_data": {
                    "income": float(income),
                    "spent_so_far": float(spent),
                    "projected_spend": round(projected_spend, 2),
                    "projected_balance": round(projected_balance, 2),
                    "daily_burn": round(daily_burn, 2),
                },
            }]

    return []


def check_weekend_vs_weekday(db: Session, user_id: str, month_year: str) -> list[InsightObject]:
    user_id = _to_uuid(user_id)  # type: ignore
    """Surface weekend spending patterns."""
    year, month = int(month_year[:4]), int(month_year[5:7])
    txns = (
        db.query(Transaction)
        .filter(
            Transaction.user_id == user_id,
            Transaction.type == TransactionType.expense,
            Transaction.is_void.is_(False),
        )
        .all()
    )
    month_txns = [t for t in txns if t.date.year == year and t.date.month == month]

    weekend_amounts = [float(t.amount) for t in month_txns if t.date.weekday() >= 5]
    weekday_amounts = [float(t.amount) for t in month_txns if t.date.weekday() < 5]

    if not weekend_amounts or not weekday_amounts:
        return []

    weekend_avg = sum(weekend_amounts) / len(weekend_amounts)
    weekday_avg = sum(weekday_amounts) / len(weekday_amounts)

    if weekend_avg > weekday_avg * 1.5:
        ratio = weekend_avg / weekday_avg if weekday_avg > 0 else 0
        return [{
            "type": "weekend_spike",
            "severity": "info",
            "message": f"You spend {ratio:.1f}x more on weekends than weekdays on average.",
            "supporting_data": {
                "weekend_avg": round(weekend_avg, 2),
                "weekday_avg": round(weekday_avg, 2),
                "ratio": round(ratio, 2),
            },
        }]
    return []


def check_recurring_cost_sweep(db: Session, user_id: str, month_year: str) -> list[InsightObject]:
    user_id = _to_uuid(user_id)  # type: ignore
    """Show recurring costs as % of income."""
    year, month = int(month_year[:4]), int(month_year[5:7])
    txns = (
        db.query(Transaction)
        .filter(
            Transaction.user_id == user_id,
            Transaction.type == TransactionType.income,
            Transaction.is_void.is_(False),
        )
        .all()
    )
    income = sum(float(t.amount) for t in txns if t.date.year == year and t.date.month == month)

    recurring = db.query(RecurringPayment).filter(RecurringPayment.user_id == user_id).all()
    monthly_recurring_total = 0.0
    for r in recurring:
        if r.schedule == "monthly":
            monthly_recurring_total += float(r.amount)
        elif r.schedule == "weekly":
            monthly_recurring_total += float(r.amount) * 4.33
        elif r.schedule == "yearly":
            monthly_recurring_total += float(r.amount) / 12

    if income == 0 or not recurring:
        return []

    pct = (monthly_recurring_total / income) * 100
    severity = "info" if pct < 30 else "warning" if pct < 50 else "danger"

    return [{
        "type": "unused_subscription",
        "severity": severity,
        "message": f"Your {len(recurring)} recurring payments total ${monthly_recurring_total:.0f}/mo — {pct:.0f}% of your income.",
        "supporting_data": {
            "recurring_count": len(recurring),
            "monthly_total": round(monthly_recurring_total, 2),
            "income": round(income, 2),
            "pct_of_income": round(pct, 1),
        },
    }]


def run_all_insights(db: Session, user_id: str, month_year: str) -> list[InsightObject]:
    """Entry point. Runs all checks and returns combined insight list."""
    insights: list[InsightObject] = []
    insights.extend(check_spend_vs_last_month(db, user_id, month_year))
    insights.extend(check_burn_rate_forecast(db, user_id, month_year))
    insights.extend(check_weekend_vs_weekday(db, user_id, month_year))
    insights.extend(check_recurring_cost_sweep(db, user_id, month_year))
    return insights
