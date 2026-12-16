from sqlalchemy import create_engine, event
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.config import settings

# SQLite (dev তে সহজ, production এ PostgreSQL দিতে পারো)
def engine_options(url: str) -> dict:
    """check_same_thread শুধু SQLite বোঝে; PostgreSQL driver এই option পেলে connect করতে পারে না।"""
    if url.startswith("sqlite"):
        return {"connect_args": {"check_same_thread": False}}
    return {"pool_pre_ping": True}


engine = create_engine(settings.DATABASE_URL, **engine_options(settings.DATABASE_URL))


def _enable_sqlite_foreign_keys(dbapi_connection, _record):
    """SQLite ignores FOREIGN KEY / ON DELETE CASCADE unless this pragma is on."""
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


if settings.DATABASE_URL.startswith("sqlite"):
    event.listen(engine, "connect", _enable_sqlite_foreign_keys)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """FastAPI dependency — DB session inject করে, শেষে close করে।"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_tables():
    """App start হলে সব table auto-create হবে।"""
    from app.models import user, farm  # noqa: F401 — import করলেই table register হয়
    Base.metadata.create_all(bind=engine)
