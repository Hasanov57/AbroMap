"""The API must stay up, and say so clearly, while the database is unreachable."""

import sys

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from app.config import settings
from app.db import engine_options_for, get_db
from app.main import app
from scripts import bootstrap


@pytest.fixture
def offline_client():
    # Nothing listens on port 1, so every query raises OperationalError.
    broken = create_engine("postgresql+psycopg://user:secret@127.0.0.1:1/none")

    def override_db():
        with Session(broken) as session:
            yield session

    app.dependency_overrides[get_db] = override_db
    try:
        yield TestClient(app, raise_server_exceptions=False)
    finally:
        app.dependency_overrides.clear()
        broken.dispose()


def test_database_outage_returns_readable_503_with_cors(offline_client):
    response = offline_client.get("/api/v1/countries", headers={"Origin": settings.frontend_origin})
    assert response.status_code == 503
    assert response.json() == {"detail": "database_unavailable"}
    assert response.headers["retry-after"]
    assert response.headers["access-control-allow-origin"] == settings.frontend_origin
    assert "secret" not in response.text


def test_health_is_up_but_ready_reports_outage(offline_client):
    assert offline_client.get("/api/v1/health").status_code == 200
    assert offline_client.get("/api/v1/ready").status_code == 503


def test_ready_when_database_answers(client):
    assert client.get("/api/v1/ready").json() == {"status": "ready"}


def test_postgres_connections_time_out():
    options = engine_options_for("postgresql+psycopg://user@host/db")
    assert options["connect_args"]["connect_timeout"] <= 15


def test_bootstrap_separates_outage_from_broken_step(monkeypatch):
    def unreachable():
        raise OperationalError("select 1", {}, Exception("down"))

    monkeypatch.setattr(bootstrap, "check_database", unreachable)
    assert bootstrap.run_once() == bootstrap.DATABASE_UNAVAILABLE

    monkeypatch.setattr(bootstrap, "check_database", lambda: None)
    monkeypatch.setattr(bootstrap, "STEPS", ([sys.executable, "-c", "raise SystemExit(3)"],))
    assert bootstrap.run_once() == bootstrap.STEP_FAILED

    monkeypatch.setattr(bootstrap, "STEPS", ([sys.executable, "-c", "pass"],))
    assert bootstrap.run_once() == 0


def test_background_bootstrap_retries_until_database_returns(monkeypatch):
    outcomes = iter([bootstrap.DATABASE_UNAVAILABLE, bootstrap.STEP_FAILED, 0])
    waits = []
    monkeypatch.setattr(bootstrap, "run_once", lambda: next(outcomes))
    bootstrap.run_until_ready(sleep=waits.append)
    assert len(waits) == 2
