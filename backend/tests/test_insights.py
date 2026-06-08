from datetime import date, timedelta
from decimal import Decimal
from app.services.insights_service import (
    check_spend_vs_last_month,
    check_burn_rate_forecast,
    check_weekend_vs_weekday,
    check_recurring_cost_sweep,
    run_all_insights,
)
from app.models.transaction import Transaction, TransactionType
from app.models.recurring_payment import RecurringPayment
from app.models.category import Category


def make_txn(user_id, amount, txn_date, txn_type=TransactionType.expense, category_id=None):
    return Transaction(
        user_id=user_id,
        amount=Decimal(str(amount)),
        date=txn_date,
        type=txn_type,
        is_void=False,
        category_id=category_id,
    )


def test_burn_rate_danger_insight(db, test_user):
    today = date.today()
    month_year = today.strftime("%Y-%m")
    year, month = today.year, today.month

    income_txn = make_txn(test_user.id, 3000, date(year, month, 1), TransactionType.income)
    db.add(income_txn)
    for i in range(min(today.day, 28)):
        db.add(make_txn(test_user.id, 200, date(year, month, i + 1)))
    db.commit()

    insights = check_burn_rate_forecast(db, str(test_user.id), month_year)
    assert len(insights) >= 1
    assert insights[0]["type"] == "cashflow_risk"
    assert insights[0]["severity"] == "danger"
    assert "supporting_data" in insights[0]


def test_weekend_spike_insight(db, test_user):
    today = date.today()
    month_year = today.strftime("%Y-%m")
    year, month = today.year, today.month

    # Add heavy weekend spending
    from datetime import timedelta
    start = date(year, month, 1)
    for i in range(28):
        d = start + timedelta(days=i)
        amount = 100 if d.weekday() >= 5 else 10
        db.add(make_txn(test_user.id, amount, d))
    db.commit()

    insights = check_weekend_vs_weekday(db, str(test_user.id), month_year)
    assert len(insights) >= 1
    assert insights[0]["type"] == "weekend_spike"
    assert insights[0]["supporting_data"]["ratio"] > 1.5


def test_recurring_cost_sweep(db, test_user):
    today = date.today()
    month_year = today.strftime("%Y-%m")
    year, month = today.year, today.month

    income_txn = make_txn(test_user.id, 3000, date(year, month, 1), TransactionType.income)
    db.add(income_txn)

    for name in ["Netflix", "Spotify", "Gym", "AWS"]:
        r = RecurringPayment(
            user_id=test_user.id,
            name=name,
            amount=Decimal("50"),
            schedule="monthly",
            next_date=date(year, month, 15),
        )
        db.add(r)
    db.commit()

    insights = check_recurring_cost_sweep(db, str(test_user.id), month_year)
    assert len(insights) >= 1
    assert insights[0]["type"] == "unused_subscription"
    assert insights[0]["supporting_data"]["recurring_count"] == 4


def test_run_all_insights_returns_list(db, test_user):
    today = date.today()
    month_year = today.strftime("%Y-%m")
    result = run_all_insights(db, str(test_user.id), month_year)
    assert isinstance(result, list)
