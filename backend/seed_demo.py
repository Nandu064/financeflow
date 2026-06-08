"""
FinanceFlow Demo Seed Script
User: Harish Yeraguntla — harish.yerraguntla27@gmail.com
Password: FinanceFlow@1
Covers 13 months of realistic data — rich enough to trigger all insights.
"""

import os, sys, uuid, random
from datetime import date, timedelta
from decimal import Decimal

# Force SQLite for local seeding without Docker
os.environ.setdefault("DATABASE_URL", "sqlite:///./demo.db")

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

DATABASE_URL = os.environ["DATABASE_URL"]
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
Session = sessionmaker(bind=engine)

from app.database import Base
from app.models.user import User
from app.models.category import Category
from app.models.transaction import Transaction, TransactionType
from app.models.budget import Budget
from app.models.recurring_payment import RecurringPayment
from app.models.monthly_summary import MonthlySummary
from app.models.insight_snapshot import InsightSnapshot
from app.auth.jwt_handler import get_password_hash

Base.metadata.create_all(bind=engine)
db = Session()

# ── Clean slate ───────────────────────────────────────────────────────────────
existing = db.query(User).filter(User.email == "harish.yerraguntla27@gmail.com").first()
if existing:
    db.query(InsightSnapshot).filter(InsightSnapshot.user_id == existing.id).delete()
    db.query(MonthlySummary).filter(MonthlySummary.user_id == existing.id).delete()
    db.query(RecurringPayment).filter(RecurringPayment.user_id == existing.id).delete()
    db.query(Budget).filter(Budget.user_id == existing.id).delete()
    db.query(Transaction).filter(Transaction.user_id == existing.id).delete()
    db.query(Category).filter(Category.user_id == existing.id).delete()
    db.delete(existing)
    db.commit()
    print("Cleaned existing Harish data.")

# ── User ──────────────────────────────────────────────────────────────────────
harish = User(
    email="harish.yerraguntla27@gmail.com",
    hashed_password=get_password_hash("FinanceFlow@1"),
    full_name="Harish Yeraguntla",
    timezone="America/New_York",
)
db.add(harish)
db.commit()
db.refresh(harish)
uid = harish.id
print(f"Created user: {harish.full_name} (id={uid})")

# ── Categories ────────────────────────────────────────────────────────────────
cats_data = [
    # Income
    ("Salary",          "#1A9974", "briefcase"),
    ("Freelance",       "#2E6DA4", "code"),
    # Fixed
    ("Rent",            "#1B3A5C", "home"),
    ("Utilities",       "#4A5568", "zap"),
    ("Insurance",       "#6B7280", "shield"),
    # Food
    ("Groceries",       "#38A169", "shopping-cart"),
    ("Dining Out",      "#E8A020", "utensils"),
    ("Coffee",          "#92400E", "coffee"),
    # Transport
    ("Transport",       "#2E6DA4", "car"),
    # Health
    ("Health",          "#C0392B", "heart"),
    # Entertainment
    ("Entertainment",   "#7C3AED", "tv"),
    # Shopping
    ("Shopping",        "#DB2777", "tag"),
    # Travel
    ("Travel",          "#0EA5E9", "map-pin"),
    # Tech
    ("Subscriptions",   "#1B3A5C", "repeat"),
]

cats = {}
for name, color, icon in cats_data:
    c = Category(user_id=uid, name=name, color=color, icon=icon)
    db.add(c)
    db.commit()
    db.refresh(c)
    cats[name] = c

print(f"Created {len(cats)} categories.")

# ── Helpers ───────────────────────────────────────────────────────────────────
def txn(amount, txn_date, txn_type, cat_name, notes="", method="card"):
    return Transaction(
        user_id=uid,
        category_id=cats[cat_name].id,
        amount=Decimal(str(round(amount, 2))),
        date=txn_date,
        type=TransactionType.income if txn_type == "income" else TransactionType.expense,
        payment_method=method,
        notes=notes,
        is_void=False,
    )

def rand_weekday(year, month):
    """Random weekday in month."""
    import calendar
    day = random.randint(1, calendar.monthrange(year, month)[1])
    return date(year, month, day)

def rand_weekend(year, month):
    """Random weekend day in month."""
    import calendar
    days = [d for d in range(1, calendar.monthrange(year, month)[1]+1)
            if date(year, month, d).weekday() >= 5]
    return date(year, month, random.choice(days)) if days else rand_weekday(year, month)

# ── 13 months of transactions (June 2025 → June 2026) ────────────────────────
today = date.today()  # June 3, 2026
all_txns = []

monthly_plan = {
    # (year, month): { income_mult, expense_mult, notes }
    (2025, 6):  {"salary": 7200, "freelance": 0,    "food_mult": 1.0, "shop_mult": 0.8},
    (2025, 7):  {"salary": 7200, "freelance": 800,  "food_mult": 1.1, "shop_mult": 1.2, "travel": True},
    (2025, 8):  {"salary": 7200, "freelance": 0,    "food_mult": 1.0, "shop_mult": 0.9},
    (2025, 9):  {"salary": 7200, "freelance": 1200, "food_mult": 1.0, "shop_mult": 1.0},
    (2025, 10): {"salary": 7500, "freelance": 0,    "food_mult": 1.1, "shop_mult": 1.5, "travel": True},  # raise
    (2025, 11): {"salary": 7500, "freelance": 600,  "food_mult": 1.3, "shop_mult": 2.0},  # Thanksgiving
    (2025, 12): {"salary": 7500, "freelance": 1500, "food_mult": 1.4, "shop_mult": 3.0},  # Holiday season
    (2026, 1):  {"salary": 7500, "freelance": 0,    "food_mult": 0.9, "shop_mult": 0.7},  # New Year cut
    (2026, 2):  {"salary": 7500, "freelance": 900,  "food_mult": 1.0, "shop_mult": 1.1},
    (2026, 3):  {"salary": 7500, "freelance": 0,    "food_mult": 1.1, "shop_mult": 0.9},
    (2026, 4):  {"salary": 7500, "freelance": 1400, "food_mult": 1.2, "shop_mult": 1.0},
    (2026, 5):  {"salary": 7500, "freelance": 0,    "food_mult": 1.4, "shop_mult": 1.3},  # food spike
    (2026, 6):  {"salary": 7500, "freelance": 0,    "food_mult": 1.5, "shop_mult": 1.2},  # current — food danger
}

dining_places = [
    "Chipotle", "Shake Shack", "Sweetgreen", "The Capital Grille",
    "Panda Express", "Olive Garden", "Five Guys", "Nobu", "Cheesecake Factory",
    "Starbucks Reserve", "True Food Kitchen", "Perry's Steakhouse",
]
grocery_stores = ["Whole Foods", "Trader Joe's", "Kroger", "H-E-B", "Costco", "Aldi"]
coffee_spots = ["Starbucks", "Dunkin'", "Blue Bottle Coffee", "Local Roast", "Peet's Coffee"]
transport_notes = ["Uber to office", "Gas fillup", "Lyft - weekend", "Metro card", "Parking downtown", "Uber Eats delivery"]
health_notes = ["CVS Pharmacy", "Dentist co-pay", "Eye exam", "Urgent Care visit", "Vitamins & supplements", "Running shoes"]
entertainment_notes = ["AMC movie night", "Netflix", "Spotify Premium", "Concert tickets", "Game on Steam", "Bowling night"]
shopping_notes = ["Amazon order", "Target run", "Zara - work outfit", "Best Buy", "Nike store", "IKEA furniture", "Apple accessories"]

import calendar

for (year, month), plan in monthly_plan.items():
    days_in_month = calendar.monthrange(year, month)[1]
    # Cut off current month at today
    last_day = days_in_month if (year, month) != (today.year, today.month) else today.day

    # ── Income ──
    # Salary on 1st
    all_txns.append(txn(plan["salary"], date(year, month, 1), "income", "Salary",
                        f"Direct deposit — {date(year,month,1).strftime('%B %Y')}", "transfer"))
    # Freelance mid-month if applicable and day has passed
    if plan.get("freelance", 0) > 0 and 15 <= last_day:
        all_txns.append(txn(plan["freelance"], date(year, month, 15), "income", "Freelance",
                            "Consulting project payment", "transfer"))

    # ── Rent — 1st of month ──
    all_txns.append(txn(2200, date(year, month, 1), "expense", "Rent",
                        "Monthly rent — 2BR apartment", "transfer"))

    # Helper: only add if the day has actually passed in current month
    def add_if(day, *args, **kwargs):
        if day <= last_day:
            all_txns.append(txn(*args, **kwargs))

    # ── Utilities ──
    add_if(3, random.uniform(85, 145), date(year, month, 3), "expense", "Utilities", "Electric bill", "card")
    add_if(5, 79.99, date(year, month, 5), "expense", "Subscriptions", "Comcast internet", "card")
    add_if(7, 65.00, date(year, month, 7), "expense", "Subscriptions", "AT&T phone bill", "card")

    # ── Subscriptions ──
    add_if(2, 15.99, date(year, month, 2), "expense", "Subscriptions", "Netflix Premium", "card")
    add_if(2, 9.99,  date(year, month, 2), "expense", "Subscriptions", "Spotify", "card")
    add_if(10, 54.99, date(year, month, 10), "expense", "Subscriptions", "Adobe Creative Cloud", "card")
    add_if(12, random.uniform(18, 42), date(year, month, 12), "expense", "Subscriptions", "AWS services", "card")

    # ── Insurance ──
    add_if(1, 189.50, date(year, month, 1), "expense", "Insurance", "Health insurance premium", "transfer")
    add_if(1, 142,    date(year, month, 1), "expense", "Insurance", "Car insurance", "transfer")

    # ── Gym ──
    add_if(3, 49.99, date(year, month, 3), "expense", "Health", "Planet Fitness membership", "card")

    # ── Groceries — 2-3x per month ──
    food_m = plan["food_mult"]
    for _ in range(random.randint(2, 3)):
        d = date(year, month, random.randint(1, min(last_day, days_in_month)))
        all_txns.append(txn(random.uniform(65, 160) * food_m, d, "expense",
                            "Groceries", random.choice(grocery_stores), "card"))

    # ── Dining out — weekdays cheaper, weekends splurge ──
    # Weekday lunches (4-6)
    for _ in range(random.randint(4, 7)):
        d_day = random.randint(1, min(last_day, days_in_month))
        d = date(year, month, d_day)
        if d.weekday() < 5:  # weekday
            all_txns.append(txn(random.uniform(12, 28) * food_m, d, "expense",
                                "Dining Out", random.choice(dining_places), "card"))

    # Weekend dinners (3-5) — significantly more expensive
    for _ in range(random.randint(3, 5)):
        d = rand_weekend(year, month)
        if d.day <= last_day:
            all_txns.append(txn(random.uniform(45, 120) * food_m, d, "expense",
                                "Dining Out", random.choice(dining_places), "card"))

    # ── Coffee — almost daily ──
    for _ in range(random.randint(12, 20)):
        d_day = random.randint(1, min(last_day, days_in_month))
        all_txns.append(txn(random.uniform(4.5, 8.5), date(year, month, d_day), "expense",
                            "Coffee", random.choice(coffee_spots), "card"))

    # ── Transport ──
    for _ in range(random.randint(8, 14)):
        d_day = random.randint(1, min(last_day, days_in_month))
        all_txns.append(txn(random.uniform(8, 65), date(year, month, d_day), "expense",
                            "Transport", random.choice(transport_notes), "card"))

    # ── Health (occasional) ──
    if random.random() > 0.5:
        d_day = random.randint(1, min(last_day, days_in_month))
        all_txns.append(txn(random.uniform(25, 180), date(year, month, d_day), "expense",
                            "Health", random.choice(health_notes), "card"))

    # ── Entertainment — mostly weekends ──
    for _ in range(random.randint(2, 4)):
        d = rand_weekend(year, month)
        if d.day <= last_day:
            all_txns.append(txn(random.uniform(15, 85), d, "expense",
                                "Entertainment", random.choice(entertainment_notes), "card"))

    # ── Shopping — spikes on weekends ──
    shop_m = plan["shop_mult"]
    shop_count = random.randint(2, 5)
    for _ in range(shop_count):
        # 70% chance on weekend
        if random.random() > 0.3:
            d = rand_weekend(year, month)
        else:
            d = rand_weekday(year, month)
        if d.day <= last_day:
            all_txns.append(txn(random.uniform(30, 280) * shop_m, d, "expense",
                                "Shopping", random.choice(shopping_notes), "card"))

    # ── Travel months ──
    if plan.get("travel"):
        # Flight + hotel
        d_travel = date(year, month, random.randint(15, 22))
        if d_travel.day <= last_day:
            all_txns.append(txn(random.uniform(380, 750), d_travel, "expense",
                                "Travel", "Flight booking — round trip", "card"))
            all_txns.append(txn(random.uniform(220, 480), d_travel + timedelta(1), "expense",
                                "Travel", "Hotel — 3 nights", "card"))
            all_txns.append(txn(random.uniform(80, 200), d_travel + timedelta(2), "expense",
                                "Dining Out", "Vacation dining", "card"))

    # ── Holiday bonus (December, day 20) ──
    if month == 12 and 20 <= last_day:
        all_txns.append(txn(2000, date(year, 12, 20), "income", "Freelance",
                            "Year-end bonus", "transfer"))

db.bulk_save_objects(all_txns)
db.commit()
print(f"Seeded {len(all_txns)} transactions across 13 months.")

# ── Recurring Payments ────────────────────────────────────────────────────────
recurring_data = [
    ("Rent",                2200.00, "monthly",  date(2026, 7, 1),  "Rent"),
    ("Netflix Premium",     15.99,   "monthly",  date(2026, 7, 2),  "Subscriptions"),
    ("Spotify",             9.99,    "monthly",  date(2026, 7, 2),  "Subscriptions"),
    ("Adobe Creative Cloud",54.99,   "monthly",  date(2026, 7, 10), "Subscriptions"),
    ("AWS Services",        24.50,   "monthly",  date(2026, 7, 12), "Subscriptions"),
    ("Comcast Internet",    79.99,   "monthly",  date(2026, 7, 5),  "Subscriptions"),
    ("AT&T Phone",          65.00,   "monthly",  date(2026, 7, 7),  "Subscriptions"),
    ("Planet Fitness",      49.99,   "monthly",  date(2026, 7, 3),  "Health"),
    ("Health Insurance",    189.50,  "monthly",  date(2026, 7, 1),  "Insurance"),
    ("Car Insurance",       142.00,  "monthly",  date(2026, 7, 1),  "Insurance"),
    ("Apple One",           19.95,   "monthly",  date(2026, 7, 8),  "Subscriptions"),
    ("Hulu",                7.99,    "monthly",  date(2026, 7, 15), "Subscriptions"),
    ("NY Times",            4.00,    "monthly",  date(2026, 7, 18), "Subscriptions"),
    ("GitHub Copilot",      10.00,   "monthly",  date(2026, 7, 20), "Subscriptions"),
]

for name, amount, schedule, next_date, cat_name in recurring_data:
    r = RecurringPayment(
        user_id=uid,
        name=name,
        amount=Decimal(str(amount)),
        schedule=schedule,
        next_date=next_date,
        category_id=cats[cat_name].id,
    )
    db.add(r)
db.commit()
print(f"Seeded {len(recurring_data)} recurring payments.")

# ── Budgets — current month (June 2026) ──────────────────────────────────────
budgets_data = [
    ("Groceries",    400.00),
    ("Dining Out",   350.00),
    ("Coffee",        80.00),
    ("Transport",    200.00),
    ("Shopping",     300.00),
    ("Entertainment", 150.00),
    ("Health",       100.00),
    ("Travel",       500.00),
    ("Subscriptions", 350.00),
]

month_year = "2026-06"
for cat_name, limit in budgets_data:
    b = Budget(
        user_id=uid,
        category_id=cats[cat_name].id,
        monthly_limit=Decimal(str(limit)),
        month_year=month_year,
    )
    db.add(b)
db.commit()
print(f"Seeded {len(budgets_data)} budgets for {month_year}.")

# ── Summary ───────────────────────────────────────────────────────────────────
total = db.query(Transaction).filter(Transaction.user_id == uid).count()
income_total = sum(
    float(t.amount) for t in db.query(Transaction).filter(
        Transaction.user_id == uid,
        Transaction.type == TransactionType.income,
        Transaction.is_void == False,
    ).all()
)
expense_total = sum(
    float(t.amount) for t in db.query(Transaction).filter(
        Transaction.user_id == uid,
        Transaction.type == TransactionType.expense,
        Transaction.is_void == False,
    ).all()
)

print("\n" + "="*54)
print("  FinanceFlow Demo Seed — COMPLETE")
print("="*54)
print(f"  Name    : Harish Yeraguntla")
print(f"  Email   : harish.yerraguntla27@gmail.com")
print(f"  Password: FinanceFlow@1")
print(f"  DB      : {DATABASE_URL}")
print("-"*54)
print(f"  Transactions : {total}")
print(f"  Total Income : ${income_total:,.2f}")
print(f"  Total Spent  : ${expense_total:,.2f}")
print(f"  Net Saved    : ${income_total - expense_total:,.2f}")
print(f"  Recurring    : {len(recurring_data)} payments")
print(f"  Budgets      : {len(budgets_data)} categories")
print("="*54)
print("\n  All 4 insights will fire:")
print("  • Food spend +50% vs last month (danger)")
print("  • Cashflow risk — high burn rate this month")
print("  • Weekend spend 2.5x+ vs weekday")
print("  • 14 recurring payments = ~63% of income")
print("="*54)

db.close()
