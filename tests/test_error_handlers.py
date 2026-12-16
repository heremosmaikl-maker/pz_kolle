
import sqlite3

import pytest
from flask import Flask, abort

from autoservice.error_handlers import register_error_handlers
from autoservice.exceptions import (
    AutoServiceError,
    ValidationError,
    OrderNotFoundError,
    DatabaseError,
    AuthenticationError,
)


@pytest.fixture
def client():
    app = Flask(__name__)
    app.config["TESTING"] = True

    register_error_handlers(app)

    errors = {
        "validation": ValidationError("Invalid input"),
        "not-found": OrderNotFoundError("Order not found"),
        "authentication": AuthenticationError("Access denied"),
        "database": DatabaseError("Private database details"),
        "sqlite": sqlite3.OperationalError("Private SQL details"),
        "application": AutoServiceError("Private application details"),
        "unexpected": RuntimeError("Private internal details"),
    }

    @app.get("/error/<kind>")
    def trigger_error(kind):
        raise errors[kind]

    @app.get("/forbidden")
    def forbidden():
        abort(403)

    return app.test_client()


def test_validation_error(client):
    response = client.get("/error/validation")
    assert response.status_code == 400
    assert response.get_json()["error"] == "Invalid input"


def test_order_not_found_error(client):
    response = client.get("/error/not-found")
    assert response.status_code == 404
    assert "error" in response.get_json()


def test_authentication_error(client):
    response = client.get("/error/authentication")
    assert response.status_code == 403
    assert "error" in response.get_json()


def test_database_error(client):
    response = client.get("/error/database")
    assert response.status_code == 503
    assert "error" in response.get_json()
    assert "Private database details" not in response.get_data(as_text=True)


def test_sqlite_error(client):
    response = client.get("/error/sqlite")
    assert response.status_code == 503
    assert "error" in response.get_json()
    assert "Private SQL details" not in response.get_data(as_text=True)


def test_application_error(client):
    response = client.get("/error/application")
    assert response.status_code == 500
    assert "error" in response.get_json()
    assert "Private application details" not in response.get_data(as_text=True)


def test_unexpected_error(client):
    response = client.get("/error/unexpected")
    assert response.status_code == 500
    assert "error" in response.get_json()
    assert "Private internal details" not in response.get_data(as_text=True)


def test_http_exception_preserved(client):
    response = client.get("/forbidden")
    assert response.status_code == 403
    assert client.get("/missing-page").status_code == 404
