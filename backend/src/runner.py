# src/runner.py
import pandas as pd
import numpy as np
import json
from src.models.db import SessionLocal, engine, Base
from src.models.provider_model import Provider
from src.models.cache_model import NpiCache, GeocodeCache
from src.agents.validation_agent import ValidationAgent

# Create all tables if not present
Base.metadata.create_all(bind=engine)

def _sanitize_value(v):
    """Convert pandas/numpy values to JSON-serializable Python values."""
    # None
    if v is None:
        return None
    # pandas NaN / numpy NaN
    if isinstance(v, float) and (pd.isna(v) or np.isnan(v)):
        return None
    # pandas NA (pd.NA)
    try:
        if pd.isna(v):
            return None
    except Exception:
        pass
    # numpy scalar -> python scalar
    if isinstance(v, (np.integer, np.int_)):
        return int(v)
    if isinstance(v, (np.floating, np.float64)):
        return float(v)
    if isinstance(v, (np.bool_)):
        return bool(v)
    # bytes -> decode
    if isinstance(v, (bytes, bytearray)):
        try:
            return v.decode('utf-8')
        except Exception:
            return str(v)
    # default: return as-is (strings, dicts, lists)
    return v

def sanitize_record(rec: dict) -> dict:
    """Sanitize an entire provider record dict produced by pandas.DataFrame.iterrows()."""
    clean = {}
    for k, v in rec.items():
        clean_v = _sanitize_value(v)
        clean[k] = clean_v
    return clean

def run_batch(csv_path, output_csv="data/outputs/updated_providers.csv"):
    df = pd.read_csv(csv_path)
    session = SessionLocal()
    agent = ValidationAgent(db_session=session)
    results = []
    for _, row in df.iterrows():
        rec = row.to_dict()
        rec = sanitize_record(rec)

        # ensure provider_id exists
        if not rec.get('provider_id'):
            # create a pseudo id if missing (optional)
            rec['provider_id'] = str(pd.util.testing.rands(8))  # tiny unique-ish fallback

        # call validation agent (agent will persist into DB)
        res = agent.validate(rec)
        results.append(res)

    out = pd.DataFrame(results)
    # make sure JSON serializable columns are objects (not strings)
    out.to_csv(output_csv, index=False)
    print(f"Wrote {len(out)} validated records to {output_csv}")
    session.close()

if __name__ == '__main__':
    run_batch('data/providers_sample.csv')
