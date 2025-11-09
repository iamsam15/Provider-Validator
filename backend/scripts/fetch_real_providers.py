import requests, csv, uuid

def fetch_sample_providers(term="john", city="bethesda", count=5):
    url = "https://clinicaltables.nlm.nih.gov/api/npi_org/v3/search"
    params = {"terms": f"{term} {city}", "maxList": count,
              "df": "NPI,name.full,provider_type,addr_practice.full"}
    r = requests.get(url, params=params)
    data = r.json()[3]
    rows = []
    for i, row in enumerate(data):
        rows.append({
            "provider_id": str(uuid.uuid4()),
            "name": row[1],
            "specialty": row[2],
            "address": row[3],
            "phone": "",
            "license": "",
            "website": ""
        })
    with open("data/providers_sample.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print("✅ Sample providers saved to data/providers_sample.csv")

fetch_sample_providers()
