# src/services/cache_service.py
from ..models.cache_model import NpiCache, GeocodeCache
from ..models.db import SessionLocal
import datetime
from . import npi_service, gmaps_service

# normalize helpers
def _norm_query(s: str):
    if not s:
        return ""
    return " ".join(s.upper().strip().split())

def get_npi_cache_record(session, name, location=""):
    key = _norm_query(f"{name} {location}")
    rec = session.query(NpiCache).filter_by(query=key).first()
    return rec  # may be None or a record with result == None

def get_geocode_cache_record(session, address):
    key = _norm_query(address)
    rec = session.query(GeocodeCache).filter_by(query=key).first()
    return rec  # may be None or a record with result == None

def set_npi_cache(session, name, location, result):
    key = _norm_query(f"{name} {location}")
    rec = session.query(NpiCache).filter_by(query=key).first()
    if rec:
        rec.result = result
        rec.fetched_at = datetime.datetime.utcnow()
    else:
        rec = NpiCache(query=key, result=result)
        session.add(rec)
    session.commit()
    return rec

def set_geocode_cache(session, address, result, source=None):
    key = _norm_query(address)
    rec = session.query(GeocodeCache).filter_by(query=key).first()
    if rec:
        rec.result = result
        rec.source = source
        rec.fetched_at = datetime.datetime.utcnow()
    else:
        rec = GeocodeCache(query=key, result=result, source=source)
        session.add(rec)
    session.commit()
    return rec

# high-level helpers that fallback to calling the APIs only on true misses
def lookup_npi_with_cache(session, name, location=""):
    """
    Returns: results (list or None). If a cache record exists we return its result (may be None).
    Only calls external API when no cache record exists.
    """
    rec = get_npi_cache_record(session, name, location)
    if rec is not None:
        # cache exists (could be rec.result == None) -> return cached result
        return rec.result
    # cache miss -> call API
    results = npi_service.lookup_npi_by_name(name, location=location, max_results=5)
    set_npi_cache(session, name, location, results)
    return results

def geocode_with_cache(session, address):
    """
    Returns: (result_dict_or_None, source_or_None).

    Logic:
    - If cache record exists AND its source == 'google' AND result is not None:
        -> return cached (do NOT call external APIs)
    - Otherwise:
        -> call gmaps_service.verify_address() (tries Google then Nominatim)
        -> store returned value (even None) with its source
        -> return the result
    """
    rec = get_geocode_cache_record(session, address)
    # Honor cached Google results only
    if rec is not None and rec.source == "google" and rec.result is not None:
        return rec.result, rec.source

    # Otherwise: cache miss or cached value not from Google -> call APIs
    res = gmaps_service.verify_address(address)
    if res:
        # store whatever service returned (google OR nominatim)
        set_geocode_cache(session, address, res, res.get("source"))
        return res, res.get("source")

    # No result from services -> cache None to avoid repeated failing calls
    set_geocode_cache(session, address, None, None)
    return None, None
