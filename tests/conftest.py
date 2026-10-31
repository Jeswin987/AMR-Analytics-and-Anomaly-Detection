# tests/conftest.py
"""
Shared fixtures for the backend test suite.

The environment is set up BEFORE any `backend` import, and that ordering is
load-bearing:

  - `backend/config.py` raises at import time when DATABASE_URL or
    DB_PASSWORD is missing, so they must exist before `Config` is built.
  - importing `backend.services.analytics_service` constructs a module-level
    AnalyticsService(), which performs a real InfluxDB health call. Pointing
    INFLUX_URL at a closed port makes that call fail in milliseconds instead
    of waiting out the client's 10 second default.
  - the readiness probe tests read INFLUX_TOKEN, INFLUX_ORG, INFLUX_BUCKET and
    HEALTH_TIMEOUT_SECONDS through Config. An unset INFLUX_TOKEN makes
    check_influx() return "down" before reaching the fake client, so without
    a value here those tests pass only when a real `.env` supplies one.

Every variable `backend/config.py` reads is pinned, including the ones no
test uses, so nothing from a developer's `.env` or shell (credentials,
database names, Flask settings) leaks into the suite or its output.
`load_dotenv()` does not override variables already present in the
environment, so these assignments win over a real `.env` and keep the suite
hermetic: it gives the same result with or without one.
"""
import os

os.environ['DATABASE_URL'] = 'postgresql+psycopg2://test:test@127.0.0.1:1/testdb'
os.environ['DB_USER'] = 'test'
os.environ['DB_PASSWORD'] = 'test'
os.environ['DB_HOST'] = '127.0.0.1'
os.environ['DB_PORT'] = '1'
os.environ['DB_NAME'] = 'testdb'
os.environ['INFLUX_URL'] = 'http://127.0.0.1:1'
os.environ['INFLUX_TOKEN'] = 'test-token'
os.environ['INFLUX_ORG'] = 'test-org'
os.environ['INFLUX_BUCKET'] = 'test-bucket'
os.environ['HOURS_WINDOW'] = '24'
os.environ['HEALTH_TIMEOUT_SECONDS'] = '2.0'
os.environ['FLASK_DEBUG'] = 'false'
os.environ['FLASK_HOST'] = '127.0.0.1'
os.environ['FLASK_PORT'] = '5001'

import pytest

from backend.app import create_app


@pytest.fixture
def app():
    application = create_app()
    application.config.update(TESTING=True)
    return application


@pytest.fixture
def client(app):
    return app.test_client()
