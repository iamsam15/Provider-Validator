from sqlalchemy import Column, Integer, String, Float, JSON, DateTime
from .db import Base
import datetime

class Provider(Base):
    __tablename__ = "providers"
    id = Column(Integer, primary_key=True, index=True)
    provider_id = Column(String, unique=True, index=True)
    name = Column(String)
    specialty = Column(String)
    address = Column(String)
    phone = Column(String)
    license = Column(String)
    website = Column(String)
    confidence = Column(Float, default=0.0)
    raw = Column(JSON)                 # original input or last raw record
    npi_raw = Column(JSON)             # cached NPI lookup result
    geocode_raw = Column(JSON)         # cached geocode result
    geocode_source = Column(String)    # which geocode service used
    updated_at = Column(DateTime, default=datetime.datetime.utcnow)
