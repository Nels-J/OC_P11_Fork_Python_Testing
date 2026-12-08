import pytest

import server


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(
        server,
        "clubs",
        [
            {"name": "Test Club", "email": "test@example.com", "points": "10"},
            {"name": "Another Club", "email": "another@example.com", "points": "20"},
        ],
    )
    monkeypatch.setattr(
        server,
        "competitions",
        [
            {"name": "Test Competition", "date": "2026-01-01", "numberOfPlaces": "5"},
            {
                "name": "Another Competition",
                "date": "2026-02-01",
                "numberOfPlaces": "10",
            },
            {"name": "Past Competition", "date": "2020-01-01", "numberOfPlaces": "5"},
        ],
    )

    return server.app.test_client()


def test_show_summary_renders_club_and_competitions(client):
    response = client.post("/showSummary", data={"email": "test@example.com"})

    assert response.status_code == 200
    assert b"test@example.com" in response.data
    assert b"Test Competition" in response.data


def test_show_summary_strips_whitespace_from_email(client):
    response = client.post("/showSummary", data={"email": " test@example.com "})

    assert response.status_code == 200
    assert b"test@example.com" in response.data


def test_show_summary_rejects_empty_email(client):
    response = client.post("/showSummary", data={"email": "   "})

    assert response.status_code == 400
    assert b"Empty email not allowed" in response.data


def test_show_summary_returns_not_found_for_unknown_email(client):
    response = client.post("/showSummary", data={"email": "unknown@example.com"})

    assert response.status_code == 404
    assert b"No club found with the provided email" in response.data
