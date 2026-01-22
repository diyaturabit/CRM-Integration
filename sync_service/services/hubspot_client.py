import httpx
from config import HUBSPOT_TOKEN
from models.HubspotContact import HubspotContact

HUBSPOT_URL="https://api.hubapi.com/crm/v3/objects/contacts"

async def create_contact(customer:HubspotContact):
    headers={
        "Authorization":f"Bearer {HUBSPOT_TOKEN}",
        "Content-Type":"application/json"
    }
    payload={
        "properties":customer.dict(exclude_none=True)
    }
    async with httpx.AsyncClient(timeout=30.0) as client:
        response=await client.post(
            HUBSPOT_URL,
            json=payload,
            headers=headers
        )
    print("Hubspot called")
    response.raise_for_status()
    return response.json()