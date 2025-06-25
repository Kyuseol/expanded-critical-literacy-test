"""
Database session dependency utilities.

This module previously created **another** SQLAlchemy engine instance, which led to:

1.   Duplicate connection pools and unnecessary resource usage.
2.   Different connection (and therefore `connect_args`) settings from the primary
     engine defined in `app.db.base`. In the case of SQLite, omitting
     `check_same_thread=False` caused sporadic `sqlite3.ProgrammingError` or
     seemingly random *500 / 503* errors because SQLite connections were being
     reused across different threads.

To resolve these issues we now import the already-configured `SessionLocal` from
`app.db.base`, ensuring a single, correctly-configured engine is shared across
the whole application.
"""

# Use the **shared** session factory configured in app.db.base
from app.db.base import SessionLocal


def get_db():
    """FastAPI dependency that provides a database session and guarantees it is
    closed after the request is finished."""

    db = SessionLocal()
    try:
        yield db
    finally:
        db.close() 