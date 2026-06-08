from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import create_tables
from app.graphql.schema import graphql_router

app = FastAPI(title="FinanceFlow API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(graphql_router, prefix="/graphql")


@app.on_event("startup")
def on_startup():
    create_tables()
    _run_migrations()


def _run_migrations():
    """Apply additive column migrations that create_all won't handle on existing tables."""
    from app.database import engine
    with engine.connect() as conn:
        # is_recurring added after initial schema — safe to add if missing
        try:
            conn.execute(__import__('sqlalchemy').text(
                "ALTER TABLE transactions ADD COLUMN is_recurring BOOLEAN NOT NULL DEFAULT 0"
            ))
            conn.commit()
        except Exception:
            pass  # column already exists — ignore


@app.get("/health")
def health():
    return {"status": "ok", "service": "FinanceFlow API"}
