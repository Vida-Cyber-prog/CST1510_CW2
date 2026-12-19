from unittest import mock
import pandas as pd
import requests

from app_model.ai import ask_ai, build_data_summary
from app_model.db import connect_database
from app_model.records import add_record, count_records, delete_record, get_all_records, search_records, update_record
from app_model.schema import create_user_table
from app_model.users import User, generate_hash,get_user, login_user, register_user
from fetch_data import DataFetcher

def make_db(tmp_path):
    """A fresh, empty database in a temporary folder for each test."""
    conn = connect_database(tmp_path / "test.db")
    create_user_table(conn)
    return conn


def make_records(tmp_path):
    conn = make_db(tmp_path)
    pd.DataFrame({"name": ["a", "b"], "score": [1.0, 2.0]}).to_sql("records", conn, index=False)
    return conn


# ---- users ---------------------------------------------------------------------

def test_register_then_login(tmp_path):
    conn = make_db(tmp_path)
    assert register_user(conn, "anna", "longenough1")[0] is True
    assert login_user(conn, "anna", "longenough1")[0] is True


def test_wrong_password_is_refused(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "longenough1")
    assert login_user(conn, "anna", "not-the-password")[0] is False


def test_duplicate_username_is_refused(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "longenough1")
    assert register_user(conn, "ANNA", "longenough1")[0] is False


def test_password_is_not_stored_as_plain_text(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "longenough1")
    assert "longenough1" not in get_user(conn, "anna")[2]


# ---- data ----------------------------------------------------------------------

def test_add_update_delete(tmp_path):
    conn = make_records(tmp_path)
    add_record(conn, {"name": "c", "score": 3.0})
    assert count_records(conn) == 3
    update_record(conn, 1, "score", 9.0)
    assert get_all_records(conn).iloc[0]["score"] == 9.0
    delete_record(conn, 1)
    assert count_records(conn) == 2


def test_search_finds_a_known_row(tmp_path):
    conn = make_records(tmp_path)
    assert len(search_records(conn, "name", "a")) == 1


def test_unknown_column_is_blocked(tmp_path):
    conn = make_records(tmp_path)
    try:
        search_records(conn, "score; DROP TABLE records", "x")
        assert False, "should have raised an error"
    except ValueError:
        pass


# ---- AI (no network: a fake client stands in) -----------------------------------

class FakeClient:
    """Pretends to be the AI client and remembers what it was sent."""

    def __init__(self):
        self.sent = None
        self.chat = self
        self.completions = self

    def create(self, **kwargs):
        self.sent = kwargs["messages"]
        message = type("Message", (), {"content": "fake answer"})()
        choice = type("Choice", (), {"message": message})()
        return type("Response", (), {"choices": [choice]})()


def test_summary_mentions_rows_and_columns():
    text = build_data_summary(pd.DataFrame({"x": [1, 2, 3]}))
    assert "3 rows" in text and "x" in text


def test_summary_counts_the_categories():
    text = build_data_summary(pd.DataFrame({"kind": ["cat", "cat", "dog"]}))
    assert "cat: 2" in text and "dog: 1" in text


def test_ask_ai_sends_the_question_and_returns_the_answer():
    client = FakeClient()
    answer = ask_ai("How many rows?", pd.DataFrame({"x": [1, 2]}), client=client)
    assert answer == "fake answer"
    assert client.sent[-1] == {"role": "user", "content": "How many rows?"}


def test_ask_ai_without_a_key_does_not_crash():
    assert "No API key" in ask_ai("hi", pd.DataFrame({"x": [1]}))

def test_short_password_is_refused(tmp_path):
    conn = make_db(tmp_path)
    assert register_user(conn, "anna", "short")[0] is False

def test_sql_injection_login_does_not_work(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "longenough1")
    assert login_user(conn, "' OR '1'='1", "anything")[0] is False

def test_user_class_checks_password_and_role():
    user = User(1, "anna", generate_hash("longenough1"), "admin")
    assert user.check_password("longenough1") is True
    assert user.check_password("wrong") is False
    assert user.is_admin() is True
    assert str(user) == "anna (admin)"

def test_fetcher_drops_rows_with_missing_language(tmp_path):
    reply = mock.Mock()
    reply.json.return_value = [
        {"name": "a", "language": "Python", "extra": 1},
        {"name": "b", "language": None, "extra": 2}
    ]
    fetcher = DataFetcher("http://fake",keep=["name","language"], must_have=["language"])
    with mock.patch("requests.get", return_value=reply):
        assert fetcher.run(tmp_path / "raw.csv") is True
    saved = pd.read_csv(tmp_path / "raw.csv")
    assert list(saved["name"]) == ["a"]

def test_fetcher_returns_false_when_api_fails(tmp_path):
    fetcher = DataFetcher("http://fake")
    with mock.patch("requests.get", side_effect=requests.ConnectionError("no internet")):
        assert fetcher.run(tmp_path / "raw.csv") is False