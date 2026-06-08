import strawberry
from strawberry.fastapi import GraphQLRouter
from strawberry.types import Info
from typing import Optional, List
from datetime import date
from uuid import UUID
import strawberry.scalars
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.models.category import Category
from app.models.transaction import Transaction, TransactionType
from app.models.budget import Budget
from app.models.recurring_payment import RecurringPayment
from app.models.monthly_summary import MonthlySummary
from app.auth.jwt_handler import get_password_hash, verify_password, create_access_token, decode_token
from app.services import insights_service
from fastapi import Depends, Request
import json


# ── Strawberry Types ──────────────────────────────────────────────────────────

@strawberry.type
class UserType:
    id: UUID
    email: str
    full_name: Optional[str]
    timezone: str


@strawberry.type
class CategoryType:
    id: UUID
    name: str
    color: str
    icon: str


@strawberry.type
class TransactionType_GQL:
    id: UUID
    amount: float
    date: date
    type: str
    payment_method: Optional[str]
    notes: Optional[str]
    is_void: bool
    is_recurring: bool
    category: Optional[CategoryType]


@strawberry.type
class BudgetType:
    id: UUID
    category: CategoryType
    monthly_limit: float
    month_year: str
    spent: float
    status: str  # "green" | "yellow" | "red"


@strawberry.type
class RecurringPaymentType:
    id: UUID
    name: str
    amount: float
    schedule: str
    next_date: date
    category: Optional[CategoryType]


@strawberry.type
class MonthlySummaryType:
    month_year: str
    total_income: float
    total_expense: float
    net: float
    budget_adherence_score: float


@strawberry.type
class InsightType:
    type: str
    severity: str
    message: str
    supporting_data: str  # JSON string


@strawberry.type
class CashflowPoint:
    date: date
    balance: float
    projected: bool


@strawberry.type
class AuthPayload:
    token: str
    user: UserType


@strawberry.type
class HealthScore:
    grade: str
    score: float
    savings_rate: float
    budget_adherence: float
    recurring_ratio: float


# ── Context helper ────────────────────────────────────────────────────────────

def get_current_user(info) -> Optional[User]:
    request: Request = info.context["request"]
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        return None
    token = auth[7:]
    payload = decode_token(token)
    if not payload:
        return None
    db: Session = info.context["db"]
    return db.query(User).filter(User.email == payload.get("sub")).first()


def require_auth(info) -> User:
    user = get_current_user(info)
    if not user:
        raise ValueError("Authentication required")
    return user


# ── Queries ───────────────────────────────────────────────────────────────────

@strawberry.type
class Query:

    @strawberry.field
    def me(self, info: Info) -> Optional[UserType]:
        user = get_current_user(info)
        if not user:
            return None
        return UserType(id=user.id, email=user.email, full_name=user.full_name, timezone=user.timezone)

    @strawberry.field
    def categories(self, info: Info) -> List[CategoryType]:
        user = require_auth(info)
        db: Session = info.context["db"]
        cats = db.query(Category).filter(Category.user_id == user.id).all()
        return [CategoryType(id=c.id, name=c.name, color=c.color, icon=c.icon) for c in cats]

    @strawberry.field
    def transactions(
        self,
        info: Info,
        month_year: Optional[str] = None,
        category_id: Optional[UUID] = None,
        is_recurring: Optional[bool] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> List[TransactionType_GQL]:
        user = require_auth(info)
        db: Session = info.context["db"]
        q = db.query(Transaction).filter(Transaction.user_id == user.id, Transaction.is_void.is_(False))
        if month_year:
            year, month = int(month_year[:4]), int(month_year[5:7])
            q = q.filter(
                Transaction.date >= date(year, month, 1),
            )
            import calendar
            last_day = calendar.monthrange(year, month)[1]
            q = q.filter(Transaction.date <= date(year, month, last_day))
        if category_id:
            q = q.filter(Transaction.category_id == category_id)
        if is_recurring is not None:
            q = q.filter(Transaction.is_recurring.is_(is_recurring))
        txns = q.order_by(Transaction.date.desc()).offset(offset).limit(limit).all()
        return [
            TransactionType_GQL(
                id=t.id,
                amount=float(t.amount),
                date=t.date,
                type=t.type.value,
                payment_method=t.payment_method,
                notes=t.notes,
                is_void=t.is_void,
                is_recurring=t.is_recurring,
                category=CategoryType(id=t.category.id, name=t.category.name, color=t.category.color, icon=t.category.icon) if t.category else None,
            )
            for t in txns
        ]

    @strawberry.field
    def budgets(self, info: Info, month_year: str) -> List[BudgetType]:
        user = require_auth(info)
        db: Session = info.context["db"]
        budgets = db.query(Budget).filter(Budget.user_id == user.id, Budget.month_year == month_year).all()
        year, month = int(month_year[:4]), int(month_year[5:7])
        import calendar
        last_day = calendar.monthrange(year, month)[1]
        results = []
        for b in budgets:
            spent = db.query(Transaction).filter(
                Transaction.user_id == user.id,
                Transaction.category_id == b.category_id,
                Transaction.type == "expense",
                Transaction.is_void.is_(False),
                Transaction.date >= date(year, month, 1),
                Transaction.date <= date(year, month, last_day),
            ).all()
            total_spent = sum(float(t.amount) for t in spent)
            limit = float(b.monthly_limit)
            ratio = total_spent / limit if limit > 0 else 0
            status = "green" if ratio < 0.7 else "yellow" if ratio < 1.0 else "red"
            results.append(BudgetType(
                id=b.id,
                category=CategoryType(id=b.category.id, name=b.category.name, color=b.category.color, icon=b.category.icon),
                monthly_limit=limit,
                month_year=month_year,
                spent=total_spent,
                status=status,
            ))
        return results

    @strawberry.field
    def recurring_payments(self, info: Info) -> List[RecurringPaymentType]:
        user = require_auth(info)
        db: Session = info.context["db"]
        payments = db.query(RecurringPayment).filter(RecurringPayment.user_id == user.id).all()

        def compute_next_date(p) -> date:
            """Return the true next occurrence based on today, not the stored value."""
            today = date.today()
            import calendar

            if p.schedule == "monthly":
                # Day of month the payment falls on
                day = p.next_date.day
                # Clamp to valid days in current month (e.g. 31st in a 30-day month)
                last_day_this_month = calendar.monthrange(today.year, today.month)[1]
                effective_day = min(day, last_day_this_month)
                candidate = date(today.year, today.month, effective_day)
                if candidate >= today:
                    return candidate
                # Already passed this month → next month
                if today.month == 12:
                    next_year, next_month = today.year + 1, 1
                else:
                    next_year, next_month = today.year, today.month + 1
                last_day_next_month = calendar.monthrange(next_year, next_month)[1]
                return date(next_year, next_month, min(day, last_day_next_month))

            elif p.schedule == "weekly":
                # Find the next occurrence on the same weekday
                weekday = p.next_date.weekday()
                days_ahead = (weekday - today.weekday()) % 7
                if days_ahead == 0:
                    days_ahead = 0  # today counts
                return today + __import__('datetime').timedelta(days=days_ahead)

            elif p.schedule == "yearly":
                candidate = date(today.year, p.next_date.month, p.next_date.day)
                if candidate >= today:
                    return candidate
                return date(today.year + 1, p.next_date.month, p.next_date.day)

            return p.next_date  # fallback

        return [
            RecurringPaymentType(
                id=p.id,
                name=p.name,
                amount=float(p.amount),
                schedule=p.schedule,
                next_date=compute_next_date(p),
                category=CategoryType(id=p.category.id, name=p.category.name, color=p.category.color, icon=p.category.icon) if p.category else None,
            )
            for p in payments
        ]

    @strawberry.field
    def monthly_summary(self, info: Info, month_year: str) -> Optional[MonthlySummaryType]:
        user = require_auth(info)
        db: Session = info.context["db"]
        year, month = int(month_year[:4]), int(month_year[5:7])
        import calendar
        last_day = calendar.monthrange(year, month)[1]
        txns = db.query(Transaction).filter(
            Transaction.user_id == user.id,
            Transaction.is_void.is_(False),
            Transaction.date >= date(year, month, 1),
            Transaction.date <= date(year, month, last_day),
        ).all()
        income = sum(float(t.amount) for t in txns if t.type == TransactionType.income)
        expense = sum(float(t.amount) for t in txns if t.type == TransactionType.expense)
        return MonthlySummaryType(
            month_year=month_year,
            total_income=income,
            total_expense=expense,
            net=income - expense,
            budget_adherence_score=0.0,
        )

    @strawberry.field
    def insights(self, info: Info, month_year: str) -> List[InsightType]:
        user = require_auth(info)
        db: Session = info.context["db"]
        raw = insights_service.run_all_insights(db, str(user.id), month_year)
        return [
            InsightType(
                type=i["type"],
                severity=i["severity"],
                message=i["message"],
                supporting_data=json.dumps(i["supporting_data"]),
            )
            for i in raw
        ]

    @strawberry.field
    def cashflow_forecast(self, info: Info, month_year: str) -> List[CashflowPoint]:
        user = require_auth(info)
        db: Session = info.context["db"]
        year, month = int(month_year[:4]), int(month_year[5:7])
        import calendar
        days_in_month = calendar.monthrange(year, month)[1]
        txns = db.query(Transaction).filter(
            Transaction.user_id == user.id,
            Transaction.is_void.is_(False),
            Transaction.date >= date(year, month, 1),
            Transaction.date <= date(year, month, days_in_month),
        ).all()

        daily: dict[int, float] = {}
        for t in txns:
            delta = float(t.amount) if t.type == TransactionType.income else -float(t.amount)
            daily[t.date.day] = daily.get(t.date.day, 0) + delta

        points = []
        running = 0.0
        today = date.today()
        for day in range(1, days_in_month + 1):
            running += daily.get(day, 0)
            current_date = date(year, month, day)
            points.append(CashflowPoint(
                date=current_date,
                balance=round(running, 2),
                projected=current_date > today,
            ))
        return points

    @strawberry.field
    def health_score(self, info: Info, month_year: str) -> Optional[HealthScore]:
        user = require_auth(info)
        db: Session = info.context["db"]
        year, month = int(month_year[:4]), int(month_year[5:7])
        import calendar
        last_day = calendar.monthrange(year, month)[1]
        txns = db.query(Transaction).filter(
            Transaction.user_id == user.id,
            Transaction.is_void.is_(False),
            Transaction.date >= date(year, month, 1),
            Transaction.date <= date(year, month, last_day),
        ).all()
        income = sum(float(t.amount) for t in txns if t.type == TransactionType.income)
        expense = sum(float(t.amount) for t in txns if t.type == TransactionType.expense)

        # For current month, project full-month expense using burn rate (after day 5 to avoid rent-spike bias)
        # Use actual expense for the health score — projected burn rate is too
        # volatile early in the month (rent + bills spike day 1-5) and makes the
        # grade misleading. Cashflow forecast uses projection separately.
        effective_expense = expense

        savings_rate = ((income - effective_expense) / income * 100) if income > 0 else 0

        recurring = db.query(RecurringPayment).filter(RecurringPayment.user_id == user.id).all()
        recurring_monthly = sum(float(r.amount) for r in recurring if r.schedule == "monthly")
        recurring_ratio = (recurring_monthly / income * 100) if income > 0 else 0

        # Budget adherence: for each budget that month, score how well the user stayed within limit.
        # Per budget: adherence = min(1.0, limit / spent) if spent > 0 else 1.0 (fully under = 1.0, over = partial credit)
        # Final budget_adherence = average of all per-budget scores * 100
        # If no budgets are set, default to 100 (no limits set = no violations).
        budgets = db.query(Budget).filter(
            Budget.user_id == user.id,
            Budget.month_year == month_year,
        ).all()
        if budgets:
            adherence_scores = []
            for b in budgets:
                spent_rows = db.query(Transaction).filter(
                    Transaction.user_id == user.id,
                    Transaction.category_id == b.category_id,
                    Transaction.type == TransactionType.expense,
                    Transaction.is_void.is_(False),
                    Transaction.date >= date(year, month, 1),
                    Transaction.date <= date(year, month, last_day),
                ).all()
                spent = sum(float(t.amount) for t in spent_rows)
                limit = float(b.monthly_limit)
                if spent == 0:
                    adherence_scores.append(1.0)
                else:
                    adherence_scores.append(min(1.0, limit / spent))
            budget_adherence = (sum(adherence_scores) / len(adherence_scores)) * 100
        else:
            budget_adherence = 100.0

        # Composite score — three components, each weighted:
        #   Savings rate  → up to 60 pts  (healthy saving is the biggest signal)
        #   Budget adherence → up to 25 pts (staying within limits)
        #   Recurring ratio  → up to 15 pts (lower fixed costs = more flexible)
        savings_component   = min(60.0, max(0.0, savings_rate * 1.2))
        adherence_component = (budget_adherence / 100) * 25
        recurring_component = max(0.0, 15.0 - (recurring_ratio * 0.3))
        score = round(savings_component + adherence_component + recurring_component, 1)
        score = max(0.0, min(100.0, score))

        # Grade aligns with the composite score (not savings rate alone)
        grade = "A" if score >= 80 else "B" if score >= 60 else "C" if score >= 40 else "D"

        return HealthScore(
            grade=grade,
            score=score,
            savings_rate=round(savings_rate, 1),
            budget_adherence=round(budget_adherence, 1),
            recurring_ratio=round(recurring_ratio, 1),
        )


# ── Mutations ─────────────────────────────────────────────────────────────────

@strawberry.type
class Mutation:

    @strawberry.mutation
    def register(self, info: Info, email: str, password: str, full_name: Optional[str] = None) -> AuthPayload:
        db: Session = info.context["db"]
        existing = db.query(User).filter(User.email == email).first()
        if existing:
            raise ValueError("Email already registered")
        user = User(email=email, hashed_password=get_password_hash(password), full_name=full_name)
        db.add(user)
        db.commit()
        db.refresh(user)
        token = create_access_token({"sub": user.email})
        return AuthPayload(
            token=token,
            user=UserType(id=user.id, email=user.email, full_name=user.full_name, timezone=user.timezone),
        )

    @strawberry.mutation
    def login(self, info: Info, email: str, password: str) -> AuthPayload:
        db: Session = info.context["db"]
        user = db.query(User).filter(User.email == email).first()
        if not user or not verify_password(password, user.hashed_password):
            raise ValueError("Invalid credentials")
        token = create_access_token({"sub": user.email})
        return AuthPayload(
            token=token,
            user=UserType(id=user.id, email=user.email, full_name=user.full_name, timezone=user.timezone),
        )

    @strawberry.mutation
    def create_category(self, info: Info, name: str, color: str = "#2E6DA4", icon: str = "circle") -> CategoryType:
        user = require_auth(info)
        db: Session = info.context["db"]
        cat = Category(user_id=user.id, name=name, color=color, icon=icon)
        db.add(cat)
        db.commit()
        db.refresh(cat)
        return CategoryType(id=cat.id, name=cat.name, color=cat.color, icon=cat.icon)

    @strawberry.mutation
    def add_transaction(
        self,
        info: Info,
        amount: float,
        date: date,
        type: str,
        category_id: Optional[UUID] = None,
        payment_method: Optional[str] = None,
        notes: Optional[str] = None,
        is_recurring: bool = False,
    ) -> TransactionType_GQL:
        user = require_auth(info)
        db: Session = info.context["db"]
        txn_type = TransactionType.income if type == "income" else TransactionType.expense
        txn = Transaction(
            user_id=user.id,
            category_id=category_id,
            amount=amount,
            date=date,
            type=txn_type,
            payment_method=payment_method,
            notes=notes,
            is_recurring=is_recurring,
        )
        db.add(txn)
        db.commit()
        db.refresh(txn)
        return TransactionType_GQL(
            id=txn.id,
            amount=float(txn.amount),
            date=txn.date,
            type=txn.type.value,
            payment_method=txn.payment_method,
            notes=txn.notes,
            is_void=txn.is_void,
            is_recurring=txn.is_recurring,
            category=CategoryType(id=txn.category.id, name=txn.category.name, color=txn.category.color, icon=txn.category.icon) if txn.category else None,
        )

    @strawberry.mutation
    def void_transaction(self, info: Info, id: UUID) -> bool:
        user = require_auth(info)
        db: Session = info.context["db"]
        txn = db.query(Transaction).filter(Transaction.id == id, Transaction.user_id == user.id).first()
        if not txn:
            raise ValueError("Transaction not found")
        txn.is_void = True
        db.commit()
        return True

    @strawberry.mutation
    def set_budget(self, info: Info, category_id: UUID, monthly_limit: float, month_year: str) -> BudgetType:
        user = require_auth(info)
        db: Session = info.context["db"]
        budget = db.query(Budget).filter(
            Budget.user_id == user.id,
            Budget.category_id == category_id,
            Budget.month_year == month_year,
        ).first()
        if budget:
            budget.monthly_limit = monthly_limit
        else:
            budget = Budget(user_id=user.id, category_id=category_id, monthly_limit=monthly_limit, month_year=month_year)
            db.add(budget)
        db.commit()
        db.refresh(budget)
        cat = db.query(Category).filter(Category.id == category_id).first()
        return BudgetType(
            id=budget.id,
            category=CategoryType(id=cat.id, name=cat.name, color=cat.color, icon=cat.icon),
            monthly_limit=float(budget.monthly_limit),
            month_year=month_year,
            spent=0.0,
            status="green",
        )

    @strawberry.mutation
    def add_recurring_payment(
        self,
        info: Info,
        name: str,
        amount: float,
        schedule: str,
        next_date: date,
        category_id: Optional[UUID] = None,
    ) -> RecurringPaymentType:
        user = require_auth(info)
        db: Session = info.context["db"]
        payment = RecurringPayment(
            user_id=user.id,
            name=name,
            amount=amount,
            schedule=schedule,
            next_date=next_date,
            category_id=category_id,
        )
        db.add(payment)
        db.commit()
        db.refresh(payment)
        return RecurringPaymentType(
            id=payment.id,
            name=payment.name,
            amount=float(payment.amount),
            schedule=payment.schedule,
            next_date=payment.next_date,
            category=None,
        )

    @strawberry.mutation
    def delete_recurring_payment(self, info: Info, id: UUID) -> bool:
        user = require_auth(info)
        db: Session = info.context["db"]
        payment = db.query(RecurringPayment).filter(RecurringPayment.id == id, RecurringPayment.user_id == user.id).first()
        if not payment:
            raise ValueError("Not found")
        db.delete(payment)
        db.commit()
        return True


# ── Schema assembly ───────────────────────────────────────────────────────────

schema = strawberry.Schema(query=Query, mutation=Mutation)


async def get_context(request: Request, db: Session = Depends(get_db)):
    return {"request": request, "db": db}


graphql_router = GraphQLRouter(schema, context_getter=get_context)
