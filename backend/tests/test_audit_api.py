from collections.abc import Generator
from types import SimpleNamespace
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.audit import record_audit
from app.db.session import Base, get_db
from app.main import app
from app.models import AuditLog, User
from app.modules.identity.dependencies import get_current_user


engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base.metadata.create_all(engine)


def get_test_db() -> Generator[Session, None, None]:
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()


def test_audit_endpoint_returns_only_current_users_events() -> None:
    db = TestingSession()
    current_user = User(id=uuid4(), email="current@example.com", password_hash="hash")
    other_user = User(id=uuid4(), email="other@example.com", password_hash="hash")
    db.add_all([current_user, other_user])
    db.flush()
    record_audit(db, current_user.id, "grade.create", "grade", "owned-grade")
    record_audit(db, other_user.id, "grade.create", "grade", "private-grade")
    db.commit()
    current_user_id = current_user.id
    db.close()

    app.dependency_overrides[get_db] = get_test_db
    app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(id=current_user_id)
    try:
        response = TestClient(app).get("/api/v1/audit/me")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert [item["resource_id"] for item in response.json()] == ["owned-grade"]


def test_record_audit_persists_action_and_metadata() -> None:
    db = TestingSession()
    user = User(id=uuid4(), email="metadata@example.com", password_hash="hash")
    db.add(user)
    db.flush()
    record_audit(
        db,
        user.id,
        "meal.reservation.create",
        "meal_reservation",
        "reservation",
        metadata={"demo": True},
    )
    db.commit()

    event = db.query(AuditLog).filter(AuditLog.actor_user_id == user.id).one()
    assert event.action == "meal.reservation.create"
    assert event.metadata_json == {"demo": True}
    db.close()
