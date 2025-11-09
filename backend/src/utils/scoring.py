from difflib import SequenceMatcher

SOURCE_WEIGHTS = {
    'npi': 0.5,
    'gmaps': 0.3,
    'website': 0.2
}

def similar(a, b):
    return SequenceMatcher(None, (a or '').lower(), (b or '').lower()).ratio()

def compute_confidence(original, npi_list, addr_info):
    score = 0.0
    if npi_list:
        top_npi = npi_list[0]
        name_sim = similar(original.get('name'), top_npi['name'])
        addr_sim = similar(original.get('address'), top_npi['address'])
        score += 0.4 * name_sim + 0.4 * addr_sim
    if addr_info:
        score += 0.2
    return round(min(score, 1.0), 3)



    # Address presence
    if addr_info:
        score += SOURCE_WEIGHTS['gmaps']


    # website match placeholder
    if original.get('website'):
        score += SOURCE_WEIGHTS['website'] * 0.8


    return round(min(score, 1.0), 3)