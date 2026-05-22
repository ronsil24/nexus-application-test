# src/core/database.py

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# The database connection string (URL).
# Defaults to localhost for local development, while Docker can override it.
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:nexus_password_2026@localhost:5432/coupon_db",
)

# The engine handles the physical connection to the PostgreSQL database
engine = create_engine(DATABASE_URL, pool_pre_ping=True)

# sessionmaker creates temporary connection pipelines (Sessions) for our code to use
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    """
    Database dependency injection.
    Opens a fresh database pipeline for each API request, and safely closes it 
    once the request is completely finished.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
