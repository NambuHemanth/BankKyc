import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from kyc_app.models import Base

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///kyc.db")
engine = create_engine(DATABASE_URL, echo=False, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

def init_db():
    Base.metadata.create_all(bind=engine)

def get_session():
    return SessionLocal()
