
import pytest
from bson import ObjectId
from pymongo.errors import PyMongoError
from unittest.mock import MagicMock

import app as app_module


@pytest.fixture
def setup_app(monkeypatch):
    fake_collection = MagicMock()
    fake_database = MagicMock()
    fake_database.students = fake_collection

    fake_admin = MagicMock()
    fake_client = MagicMock()
    fake_client.admin = fake_admin

    fake_mongo = MagicMock()
    fake_mongo.db = fake_database
    fake_mongo.cx = fake_client

    monkeypatch.setattr(app_module, "mongo", fake_mongo)

    app_module.app.config.update(
        TESTING=True,
        SECRET_KEY="test-secret"
    )

    with app_module.app.test_client() as client:
        yield client, fake_collection, fake_admin


def test_home_page_success(setup_app):
    client, collection, admin = setup_app

    collection.find.return_value.sort.return_value = []
    collection.count_documents.return_value = 0

    response = client.get("/")

    assert response.status_code == 200
    assert b"Student Dashboard" in response.data


def test_add_student_page_success(setup_app):
    client, collection, admin = setup_app

    response = client.get("/students/add")

    assert response.status_code == 200
    assert b"Add New Student" in response.data


def test_add_student_success(setup_app):
    client, collection, admin = setup_app

    response = client.post(
        "/students/add",
        data={
            "name": "Ali",
            "email": "ali@example.com",
            "course": "DevOps"
        }
    )

    assert response.status_code == 302
    collection.insert_one.assert_called_once()


def test_add_student_missing_fields(setup_app):
    client, collection, admin = setup_app

    response = client.post(
        "/students/add",
        data={
            "name": "",
            "email": "ali@example.com",
            "course": "DevOps"
        }
    )

    assert response.status_code == 200
    assert b"All fields are required" in response.data
    collection.insert_one.assert_not_called()


def test_add_student_database_failure(setup_app):
    client, collection, admin = setup_app

    collection.insert_one.side_effect = PyMongoError(
        "Database unavailable"
    )

    response = client.post(
        "/students/add",
        data={
            "name": "Ali",
            "email": "ali@example.com",
            "course": "DevOps"
        }
    )

    assert response.status_code == 200
    assert b"Could not save the student" in response.data


def test_update_student_success(setup_app):
    client, collection, admin = setup_app

    student_id = ObjectId()
    collection.find_one.return_value = {
        "_id": student_id,
        "name": "Ali",
        "email": "ali@example.com",
        "course": "DevOps"
    }

    response = client.post(
        f"/students/{student_id}/update",
        data={
            "name": "Mohammad Ali",
            "email": "ali@example.com",
            "course": "Cloud Computing"
        }
    )

    assert response.status_code == 302
    collection.update_one.assert_called_once()


def test_update_student_invalid_id(setup_app):
    client, collection, admin = setup_app

    response = client.get("/students/invalid-id/update")

    assert response.status_code == 302


def test_delete_student_success(setup_app):
    client, collection, admin = setup_app

    collection.delete_one.return_value.deleted_count = 1

    student_id = ObjectId()

    response = client.post(
        f"/students/{student_id}/delete"
    )

    assert response.status_code == 302
    collection.delete_one.assert_called_once()


def test_delete_student_invalid_id(setup_app):
    client, collection, admin = setup_app

    response = client.post("/students/invalid-id/delete")

    assert response.status_code == 302


def test_health_success(setup_app):
    client, collection, admin = setup_app

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json["status"] == "healthy"
    assert response.json["database"] == "connected"


def test_health_failure(setup_app):
    client, collection, admin = setup_app

    admin.command.side_effect = PyMongoError(
        "Database unavailable"
    )

    response = client.get("/health")

    assert response.status_code == 503
    assert response.json["status"] == "unhealthy"
    assert response.json["database"] == "disconnected"
def test_intentional_failure():
    assert 1 == 2