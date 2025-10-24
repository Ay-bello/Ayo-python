import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.db.database import get_db, Base
from app.core.security import create_access_token
from app.models import User, Service, Booking, Review
from app.models.user import UserRole
from app.core.security import get_password_hash

SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture
def client():
    return TestClient(app)

@pytest.fixture
def db():
    database = TestingSessionLocal()
    try:
        yield database
    finally:
        database.close()

@pytest.fixture
def test_user(db):
    user = User(
        name="Test User",
        email="test@example.com",
        password_hash=get_password_hash("testpass123"),
        role=UserRole.USER
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

@pytest.fixture
def test_admin(db):
    admin = User(
        name="Admin User",
        email="admin@example.com",
        password_hash=get_password_hash("adminpass123"),
        role=UserRole.ADMIN
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)
    return admin

@pytest.fixture
def user_token(test_user):
    return create_access_token(data={"sub": str(test_user.id)})

@pytest.fixture
def admin_token(test_admin):
    return create_access_token(data={"sub": str(test_admin.id)})

@pytest.fixture
def test_service(db):
    service = Service(
        title="Test Service",
        description="A test service",
        price=100.00,
        duration_minutes=60,
        is_active=True
    )
    db.add(service)
    db.commit()
    db.refresh(service)
    return service

@pytest.fixture(autouse=True)
def cleanup_db():
    yield
    database = TestingSessionLocal()
    database.query(User).delete()
    database.query(Service).delete()
    database.query(Booking).delete()
    database.query(Review).delete()
    database.commit()
    database.close()