import httpx
import asyncio
from config import HUBSPOT_TOKEN

print("HUBSPOT_TOKEN",HUBSPOT_TOKEN)
HUBSPOT_URL = "https://api.hubapi.com/crm/v3/objects/contacts"

async def test():
    headers = {
        "Authorization": f"Bearer {HUBSPOT_TOKEN}",
        "Content-Type": "application/json"
    }
    payload = {
        "properties": {
            "email": "test_401@gmail.com",
            "firstname": "Test401",
            "company": "DemoCo"
        }
    }
    async with httpx.AsyncClient() as client:
        r = await client.post(HUBSPOT_URL, json=payload, headers=headers)
        print(r.status_code, r.text)

asyncio.run(test())
