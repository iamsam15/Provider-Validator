import requests

BASE_URL = "https://clinicaltables.nlm.nih.gov/api/npi_org/v3/search"

def lookup_npi_by_name(name, location=None, max_results=5):
    terms = f"{name} {location or ''}".strip()
    params = {
        "terms": terms,
        "maxList": max_results,
        "df": "NPI,name.full,provider_type,addr_practice.full"
    }
    try:
        r = requests.get(BASE_URL, params=params, timeout=10)
        r.raise_for_status()
        data = r.json()
        # Parse minimal useful data
        total, npi_ids, _, details = data[:4]
        results = []
        for row in details:
            results.append({
                "npi": row[0],
                "name": row[1],
                "type": row[2],
                "address": row[3]
            })
        return results
    except Exception as e:
        print(f"Error in NPI lookup: {e}")
        return []
