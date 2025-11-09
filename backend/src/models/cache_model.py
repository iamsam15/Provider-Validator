# src/models/cache_model.py
from sqlalchemy import Column, Integer, String, DateTime, JSON, UniqueConstraint
from .db import Base
import datetime

class NpiCache(Base):
    __tablename__ = "npi_cache"
    id = Column(Integer, primary_key=True, index=True)
    query = Column(String, nullable=False, unique=True)  # normalized name+loc
    result = Column(JSON, nullable=False)                # raw list returned
    fetched_at = Column(DateTime, default=datetime.datetime.utcnow)

class GeocodeCache(Base):
    __tablename__ = "geocode_cache"
    id = Column(Integer, primary_key=True, index=True)
    query = Column(String, nullable=False, unique=True)  # normalized address
    result = Column(JSON, nullable=True)
    source = Column(String, nullable=True)               # "google" or "nominatim"
    fetched_at = Column(DateTime, default=datetime.datetime.utcnow)
