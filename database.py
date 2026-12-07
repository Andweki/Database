from sqlmodel import create_engine, Session, SQLModel
from typing import Generator

# SQLite database URL
DATABASE_URL = "sqlite:///./pos_database.db"

# Create engine with SQLite specific settings
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},  # Required for SQLite
    echo=True  # Set to False in production
)

def create_db_and_tables():
    """Create all database tables"""
    SQLModel.metadata.create_all(engine)
    print("✅ Database tables created successfully")

def get_session() -> Generator[Session, None, None]:
    """Dependency to get database session"""
    with Session(engine) as session:
        yield session
        