import os
import time
import requests
from ..config import GOOGLE_MAPS_KEY

GEOCODE_URL_GOOGLE = "https://maps.googleapis.com/maps/api/geocode/json"
GEOCODE_URL_NOMINATIM = "https://nominatim.openstreetmap.org/search"

# polite default user-agent for Nominatim (replace email with yours)
NOMINATIM_USER_AGENT = "provider-validator/1.0 (saumilsinghrana0529@gmail.com)"

def _verify_with_google(address):
    """Try Google Geocoding. Return dict on success, None on failure."""
    if not GOOGLE_MAPS_KEY:
        return None

    params = {"address": address, "key": GOOGLE_MAPS_KEY}
    try:
        r = requests.get(GEOCODE_URL_GOOGLE, params=params, timeout=8)
        data = r.json()
    except Exception as e:
        # network error, treat as failure and fallback
        print(f"[GoogleGeocode] request error: {e}")
        return None

    status = data.get("status")
    if status == "OK" and data.get("results"):
        best = data["results"][0]
        return {
            "source": "google",
            "formatted_address": best.get("formatted_address"),
            "location": best.get("geometry", {}).get("location"),
            "place_id": best.get("place_id"),
            "raw": best
        }
    # print reason for failure to help debug and decide fallback
    print(f"[GoogleGeocode] API request failed. Status: {status}, Error: {data.get('error_message', 'No error message')}")
    return None

def _verify_with_nominatim(address, sleep_for=1.0):
    """Fallback to Nominatim (OSM). Returns dict on success, None on no result."""
    headers = {"User-Agent": NOMINATIM_USER_AGENT}
    params = {"q": address, "format": "json", "limit": 1, "addressdetails": 1}
    try:
        r = requests.get(GEOCODE_URL_NOMINATIM, params=params, headers=headers, timeout=10)
        data = r.json()
    except Exception as e:
        print(f"[Nominatim] request error: {e}")
        return None

    # be polite: small sleep to avoid hitting public instance limits
    time.sleep(sleep_for)

    if isinstance(data, list) and len(data) > 0:
        best = data[0]
        # Nominatim returns lat/lon as strings
        loc = {"lat": float(best.get("lat")), "lng": float(best.get("lon"))}
        return {
            "source": "nominatim",
            "formatted_address": best.get("display_name"),
            "location": loc,
            "place_id": best.get("osm_id"),
            "raw": best
        }
    return None

def verify_address(address):
    """
    Try Google first (if key present). On failure, fallback to Nominatim.
    Returns: dict with keys {source, formatted_address, location, place_id, raw} or None
    """
    if not address:
        return None

    # 1) Try Google if key exists
    if GOOGLE_MAPS_KEY:
        g_res = _verify_with_google(address)
        if g_res:
            return g_res
        # if google returned None -> fall back
        # but if Google refused because of billing/quota, we still fallback

    # 2) Nominatim fallback (free, public; respect usage policy)
    n_res = _verify_with_nominatim(address)
    if n_res:
        return n_res

    # 3) final fallback: None
    return None
