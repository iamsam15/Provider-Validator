import csv
import uuid


sample = [
    {"provider_id": str(uuid.uuid4()), "name": "Alice Patel", "specialty": "Cardiology", "address": "123 Main St, Springfield, IL", "phone": "(555) 123-4567", "license": "AB12345", "website": "http://exampleclinic.com"},
    {"provider_id": str(uuid.uuid4()), "name": "Bob Kumar", "specialty": "Dermatology", "address": "456 Oak Ave, Metropolis, CA", "phone": "(555) 987-6543", "license": "XY98765", "website": "http://skincare.example"}
]


with open('data/providers_sample.csv', 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=sample[0].keys())
    writer.writeheader()
    writer.writerows(sample)


print('Wrote data/providers_sample.csv')