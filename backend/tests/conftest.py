import pytest
import os
os.environ["DATABASE_URL"] = "sqlite:///./test.db"
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base
from app.models import user, category, transaction, budget, recurring_payment, monthly_summary, insight_snapshot  # noqa

TEST_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db():
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def test_user(db):
    from app.models.user import User
    from app.auth.jwt_handler import get_password_hash
    u = User(email="test@example.com", hashed_password=get_password_hash("password123"), full_name="Test User")
    db.add(u)
    db.commit()
    db.refresh(u)
    return u
