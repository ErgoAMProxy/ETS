import os
import sys

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.database import Base, get_db  # noqa: E402
from app.models import EquipmentCondition, EquipmentStatus  # noqa: E402
from app.main import app  # noqa: E402

TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql+psycopg2://ets_user:ets_pass@localhost:5432/ets_test",
)
test_engine = create_engine(TEST_DATABASE_URL, echo=False, future=True)
TestingSessionLocal = sessionmaker(bind=test_engine, autoflush=False, autocommit=False)


@pytest.fixture(scope="function")
def db_session():
    Base.metadata.create_all(bind=test_engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=test_engine)


@pytest.fixture(scope="function")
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


@pytest.fixture(scope="function")
def client(db_session, seed):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()