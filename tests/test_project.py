import pandas as pd
import pytest
import requests

import fetch_data
from app_model.db import connect_database
from app_model.records import delete_record, load_csv, search_records, update_record
from app_model.schema import create_user_table
from app_model.users import get_user, login_user, register_user
from app_model.user_manager import UserManager


def test_register_then_login(tmp_path):
    conn = connect_database(tmp_path / "test.db")
    create_user_table(conn)

    register_user(conn, "sam", "password123")
    ok, message = login_user(conn, "sam", "password123")

    assert ok is True

def test_wrong_password_is_refused(tmp_path):
    conn = connect_database(tmp_path / "test.db")
    create_user_table(conn)

    register_user(conn, "sam", "password123")
    ok, message = login_user(conn, "sam", "notmypassword")

    assert ok is False


def test_duplicate_username_is_refused(tmp_path):
    conn = connect_database(tmp_path / "test.db")
    create_user_table(conn)

    register_user(conn, "sam", "password123")
    ok, message = register_user(conn, "sam", "password456")

    assert ok is False

def test_password_is_not_stored_as_plain_text(tmp_path):
    conn = connect_database(tmp_path / "test.db")
    create_user_table(conn)

    register_user(conn, "sam", "password123")
    user = get_user(conn, "sam")

    assert user[2] != "password123"
    assert user[2].startswith("$2")


def test_update_and_delete_a_record(tmp_path):
    conn = connect_database(tmp_path / "test.db")
    csv_file = tmp_path / "data.csv"
    pd.DataFrame({"country": ["A", "B"], "cases": [10, 20]}).to_csv(csv_file, index=False)
    load_csv(conn, csv_file)

    assert update_record(conn, 1, "cases", 99) == 1
    assert delete_record(conn, 1) == 1
    assert delete_record(conn, 1) == 0

def test_unknown_column_is_blocked(tmp_path):
    conn = connect_database(tmp_path / "test.db")
    csv_file = tmp_path / "data.csv"
    pd.DataFrame({"country": ["A"], "cases": [10]}).to_csv(csv_file, index=False)
    load_csv(conn, csv_file)

    with pytest.raises(ValueError):
        search_records(conn, "cases; DROP TABLE users", "x")


def test_tidy_data_drops_rows_missing_cases_or_continent():
    raw = pd.DataFrame({
        "country": ["A", "B", "C"],
        "continent": ["Asia", None, "Europe"],
        "cases": [100, 200, None],
        "deaths": [1, 2, 3],
        "population": [1000, 2000, 3000],
    })

    tidy = fetch_data.tidy_data(raw)

    assert list(tidy["country"]) == ["A"]


def test_get_data_returns_none_when_the_request_fails(monkeypatch):
    def broken_get(*args, **kwargs):
        raise requests.RequestException("no internet")

    monkeypatch.setattr(fetch_data.requests, "get", broken_get)

    assert fetch_data.get_data() is None

def test_account_locks_after_three_wrong_passwords(tmp_path):
    conn = connect_database(tmp_path / "test.db")
    create_user_table(conn)
    users = UserManager(conn)
    users.register("sam", "password123")

    for _ in range(3):
        users.login("sam", "wrong")
    ok, message = users.login("sam", "password123")

    assert ok is False