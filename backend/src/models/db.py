# src/models/db.py
import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from ..config import DB_URL

# Determine connect args depending on DB type
connect_args = {}
if DB_URL.startswith("sqlite"):
    # SQLite needs check_same_thread when using the same connection in different threads
    connect_args = {"check_same_thread": False}

# Create engine
# For postgres / other DBs, connect_args will be an empty dict
engine = create_engine(DB_URL, connect_args=connect_args)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base model
Base = declarative_base()
