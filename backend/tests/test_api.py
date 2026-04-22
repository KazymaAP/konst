"""Unit тесты для API endpoints"""

import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_health_check():
    """Тест проверки здоровья API"""
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "online"
    assert "version" in response.json()


def test_auth():
    """Тест аутентификации пользователя"""
    response = client.post("/api/auth", json={
        "telegram_id": 123456789,
        "first_name": "Test User",
        "username": "testuser"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert "token" in data
    assert data["telegram_id"] == 123456789


def test_auth_missing_fields():
    """Тест аутентификации с отсутствующими полями"""
    response = client.post("/api/auth", json={
        "telegram_id": 123456789
    })
    assert response.status_code != 200


def test_catalog():
    """Тест получения каталога модулей"""
    response = client.get("/api/catalog")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "modules" in data


def test_catalog_with_category():
    """Тест получения каталога с фильтром по категории"""
    response = client.get("/api/catalog?category=productivity")
    assert response.status_code == 200
    data = response.json()
    assert "modules" in data


def test_catalog_search():
    """Тест поиска модулей"""
    response = client.get("/api/catalog?search=payment")
    assert response.status_code == 200
    data = response.json()
    assert "modules" in data
