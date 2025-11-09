# src/agents/validation_agent.py
from ..utils.scoring import compute_confidence, similar
from ..models.provider_model import Provider
from ..models.db import SessionLocal
from ..services import cache_service

class ValidationAgent:
    def __init__(self, db_session=None):
        # allow passing a session; otherwise create new
        self._external_session = db_session

    def _get_session(self):
        return self._external_session or SessionLocal()

    def validate(self, provider_record):
        """
        provider_record is a dict with provider fields.
        This returns a dict result and also writes/updates the providers table.
        """
        session = self._get_session()
        name = provider_record.get("name")
        address = provider_record.get("address")
        specialty = provider_record.get("specialty")
        phone = provider_record.get("phone")
        provider_id = provider_record.get("provider_id")

        # 1) NPI lookup with cache
        npi_list = cache_service.lookup_npi_with_cache(session, name)

        # 2) Geocode with cache
        geocode_res, geocode_source = cache_service.geocode_with_cache(session, address)

        # 3) Address found logic: True if geocode exists OR NPI address similar
        address_found = False
        if geocode_res:
            address_found = True
        else:
            # fallback: check similarity with top NPI addresses
            if npi_list:
                for item in npi_list:
                    npi_addr = item.get("address") or ""
                    if similar(address, npi_addr) >= 0.70:
                        address_found = True
                        break

        # 4) compute confidence
        score = compute_confidence(provider_record, npi_list, geocode_res)

        # 5) persist or update provider row
        prov = session.query(Provider).filter_by(provider_id=provider_id).first()
        raw_input = provider_record.copy()
        if not prov:
            prov = Provider(
                provider_id=provider_id,
                name=name,
                specialty=specialty,
                address=address,
                phone=phone,
                license=provider_record.get("license"),
                website=provider_record.get("website"),
                confidence=score,
                raw=raw_input,
                npi_raw=npi_list,
                geocode_raw=geocode_res,
                geocode_source=geocode_source
            )
            session.add(prov)
        else:
            prov.name = name
            prov.specialty = specialty
            prov.address = address
            prov.phone = phone
            prov.license = provider_record.get("license")
            prov.website = provider_record.get("website")
            prov.confidence = score
            prov.raw = raw_input
            prov.npi_raw = npi_list
            prov.geocode_raw = geocode_res
            prov.geocode_source = geocode_source
        session.commit()

        # 6) Build return (same shape as before for outputs)
        result = {
            'provider_id': provider_id,
            'name': name,
            'address_found': address_found,
            'npi_raw': npi_list,
            'geocode': geocode_res,
            'geocode_source': geocode_source,
            'confidence': score
        }
        # close session if we created it here
        if not self._external_session:
            session.close()
        return result
