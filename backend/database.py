from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Note: Adjust the PostgreSQL connection URL to match your local setup
SQLALCHEMY_DATABASE_URL = "postgresql://postgres:postgres@localhost:5432/resumes_db"

engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
