"""Database configuration and session management"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

from src.app.config import settings

# Create database engine
engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False} if "sqlite" in settings.database_url else {},
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Session:
    """Dependency to get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Initialize database tables"""
    from src.app.models.user import Base as UserBase
    from src.app.models.config import Base as ConfigBase
    from src.app.models.generation import Base as GenerationBase

    UserBase.metadata.create_all(bind=engine)
    ConfigBase.metadata.create_all(bind=engine)
    GenerationBase.metadata.create_all(bind=engine)
