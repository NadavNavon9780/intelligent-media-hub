from sqlalchemy import create_engine, Column, Integer, String, DateTime
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime, UTC
import os

# Initialize database connection string, defaulting to SQLite for local development
SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./media_hub.db")

# Configure the SQLAlchemy Engine
# 'check_same_thread' is disabled for SQLite to allow FastAPI's multithreaded requests
# to share the connection pool. This argument is omitted for PostgreSQL.
if SQLALCHEMY_DATABASE_URL.startswith("sqlite"):
    engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
else:
    engine = create_engine(SQLALCHEMY_DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class MediaItem(Base):
    """
    SQLAlchemy ORM model mapping to the 'media_items' table.
    Tracks the processing state and results of uploaded media files.
    """
    __tablename__ = "media_items"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String)
    file_path = Column(String)
    media_type = Column(String, nullable=True)
    results = Column(String, nullable=True)           # Serialized JSON string of ML outputs
    status = Column(String, default="processing")
    created_at = Column(DateTime, default=lambda: datetime.now(UTC))


# Auto-generate tables if they do not exist.
# Note: For production environments, Alembic migrations should be used instead.
Base.metadata.create_all(bind=engine)
