import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event, BigInteger
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# Do not require a locally running PostgreSQL server just to run tests.
os.environ["DATABASE_URL"] = "sqlite://"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

# SQLite autoincrement requires INTEGER PRIMARY KEY, not BIGINT PRIMARY KEY.
@compiles(BigInteger, "sqlite")
def compile_bigint_as_integer(type_, compiler, **kwargs):
    return "INTEGER"

from app.database import Base, get_db  # noqa: E402
from app.models import EquipmentCondition, EquipmentStatus  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture()
def db_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
        future=True,
    )

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(dbapi_connection, _connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, future=True)
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture()
def seed(db_session):
    db_session.add_all([
        EquipmentStatus(id=1, code="IN_STOCK", title="В наличии"),
        EquipmentStatus(id=2, code="ISSUED", title="Выдано"),
        EquipmentStatus(id=3, code="IN_REPAIR", title="На ремонте"),
        EquipmentStatus(id=4, code="DECOMMISSIONED", title="Списано"),
        EquipmentCondition(id=1, code="NEW", title="Новое"),
        EquipmentCondition(id=2, code="GOOD", title="Рабочее"),
        EquipmentCondition(id=3, code="FAIR", title="С незначительными дефектами"),
        EquipmentCondition(id=4, code="DEFECTIVE", title="Неисправное"),
    ])
    db_session.commit()
    return db_session


@pytest.fixture()
def client(db_session, seed):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
