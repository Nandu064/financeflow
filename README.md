# FinanceFlow — Personal Cashflow Intelligence

A full-stack personal finance app that helps you understand spending behavior, predict cashflow pressure, and make better decisions before the month becomes stressful.

---

## Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) — must be running before you start

---

## Quick Start

### 1. Clone the repo
```bash
git clone <repo-url>
cd financeflow
```

### 2. Start all services
```bash
docker-compose up --build
```

Wait until you see all three containers healthy:
```
✔ Container financeflow-db-1        Healthy
✔ Container financeflow-backend-1   Started
✔ Container financeflow-frontend-1  Started
```

> First run takes ~2 minutes to build images and pull dependencies.

### 3. Seed the demo data
In a **new terminal** (keep docker-compose running):
```bash
docker-compose exec backend python seed_demo.py
```

You should see:
```
  Name    : Harish Yeraguntla
  Email   : harish.yerraguntla27@gmail.com
  Password: FinanceFlow@1
  Transactions : 728
  Recurring    : 14 payments
  Budgets      : 9 categories
```

### 4. Open the app
Go to **http://localhost:5173**

Login with:
- **Email:** `harish.yerraguntla27@gmail.com`
- **Password:** `FinanceFlow@1`

---

## Services

| Service  | URL                          | Description              |
|----------|------------------------------|--------------------------|
| Frontend | http://localhost:5173        | Vue 3 app                |
| Backend  | http://localhost:8000        | FastAPI + GraphQL        |
| GraphQL  | http://localhost:8000/graphql| GraphQL playground       |
| Postgres | localhost:5432               | DB (user: financeflow)   |

---

## Stopping the app
```bash
docker-compose down
```

To also wipe the database:
```bash
docker-compose down -v
```

---

## Tech Stack

| Layer    | Technology                              |
|----------|-----------------------------------------|
| Frontend | Vue 3, TypeScript, Vite, Apollo Client  |
| Backend  | FastAPI, Strawberry GraphQL, SQLAlchemy |
| Database | PostgreSQL 16                           |
| Auth     | JWT (python-jose)                       |

---

## Common Issues

**Port already in use (5173 or 8000)**
Another app is running on the same port. Either stop it, or change the ports in `docker-compose.yml`.

**Backend crashes on startup**
Make sure you're using the pinned dependencies in `requirements.txt` — do not upgrade `pydantic` or `bcrypt` independently, they have specific version requirements.

**"Invalid credentials" after seeding**
Re-run the seed script — it resets the user and data:
```bash
docker-compose exec backend python seed_demo.py
```

**Frontend shows blank / no data**
The seed script hasn't been run yet. See Step 3 above.
