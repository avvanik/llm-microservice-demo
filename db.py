"""
Database models and setup for the LLM microservice demo.
"""

from datetime import datetime
from typing import Generator

from sqlalchemy import Column, Integer, String, DateTime, create_engine
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker, Session

# Database configuration
DATABASE_URL = "sqlite:///./llm_demo.db"

# Create SQLAlchemy engine
engine = create_engine(
    DATABASE_URL, 
    connect_args={"check_same_thread": False}  # Needed for SQLite
)

# Create SessionLocal class
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create Base class for models
Base = declarative_base()


class Document(Base):
    """Document model for storing input and output text."""
    
    __tablename__ = "documents"
    
    id = Column(Integer, primary_key=True, index=True)
    input_text = Column(String, nullable=False)
    output_text = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


def create_tables():
    """Create all tables in the database."""
    Base.metadata.create_all(bind=engine)


def get_db() -> Generator[Session, None, None]:
    """
    Dependency to get database session.
    Used with FastAPI's Depends() to inject database session into endpoints.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
