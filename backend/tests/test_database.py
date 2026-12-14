"""Database engine configuration."""
from app.database import engine_options


def test_sqlite_gets_check_same_thread():
    assert engine_options("sqlite:///./agrishift.db") == {"connect_args": {"check_same_thread": False}}


def test_postgres_gets_no_sqlite_only_options():
    opts = engine_options("postgresql://user:pw@localhost:5432/agrishift_db")
    assert "connect_args" not in opts
    assert opts["pool_pre_ping"] is True
