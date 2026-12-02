"""Behavior tests. The *_is_vulnerable tests document the planted bugs; flip them when you fix one."""
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import app as app_module  # noqa: E402
import db  # noqa: E402


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "test.db")
    db.init()
    return app_module.app.test_client()


def test_leaderboard_hides_admin(client):
    body = client.get("/").get_data(as_text=True)
    assert "alice" in body and "admin" not in body


def test_search_sqli_is_vulnerable(client):
    # The comment (--) swallows the trailing %' so the OR makes every row match, admin included.
    body = client.get("/search", query_string={"q": "zzz' OR 1=1 --"}).get_data(as_text=True)
    assert "admin" in body


def test_search_reflected_xss_is_vulnerable(client):
    body = client.get("/search", query_string={"q": "<script>alert(1)</script>"}).get_data(as_text=True)
    assert "<script>alert(1)</script>" in body


def test_api_player_sqli_is_vulnerable(client):
    rows = client.get("/api/player", query_string={"name": "x' OR '1'='1"}).get_json()
    assert len(rows) == len(db.SEED)


def test_stored_xss_is_vulnerable(client):
    client.post("/player/3/bio", data={"bio": "<script>alert(2)</script>"})
    assert "<script>alert(2)</script>" in client.get("/player/3").get_data(as_text=True)


def test_greet_escapes(client):
    body = client.get("/greet", query_string={"name": "<b>x</b>"}).get_data(as_text=True)
    assert "&lt;b&gt;" in body


def test_top_players_int_cast(client):
    assert client.get("/", query_string={"n": "1 UNION SELECT 1"}).status_code == 500  # int() refuses
