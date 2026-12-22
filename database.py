import os
import certifi
from sqlalchemy.engine import make_url
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker


# =========================
# DATABASE CONFIGURATION
# =========================

def create_lab_engine():
    raw = os.getenv("DATABASE_URL")
    if raw is None:
        return create_engine("sqlite:///./labpulse.db",
                             connect_args={"check_same_thread": False})
    url = make_url(raw.strip())
    if url.get_backend_name() not in ("postgres", "postgresql"):
        raise ValueError("DATABASE_URL must be a PostgreSQL connection string.")
    url = url.set(drivername="postgresql+psycopg")
    return create_engine(
        url, pool_size=2, max_overflow=2, pool_pre_ping=True,
        hide_parameters=True,
        connect_args={"sslmode": "verify-full", "sslrootcert": certifi.where(),
                      "connect_timeout": 10, "prepare_threshold": None},
    )


engine = create_lab_engine()


# DATABASE SESSION
# =========================

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


# =========================
# BASE MODEL
# =========================

Base = declarative_base()


# =========================
# DATABASE CONNECTION
# =========================

def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()

