# import httpx
# import asyncio
# from config import HUBSPOT_TOKEN

# print("HUBSPOT_TOKEN",HUBSPOT_TOKEN)
# HUBSPOT_URL = "https://api.hubapi.com/crm/v3/objects/contacts"

# async def test():
#     headers = {
#         "Authorization": f"Bearer {HUBSPOT_TOKEN}",
#         "Content-Type": "application/json"
#     }
#     payload = {
#         "properties": {
#             "email": "test_401@gmail.com",
#             "firstname": "Test401",
#             "company": "DemoCo"
#         }
#     }
#     async with httpx.AsyncClient() as client:
#         r = await client.post(HUBSPOT_URL, json=payload, headers=headers)
#         print(r.status_code, r.text)

# asyncio.run(test())

import asyncio
from models.HubspotTickets import HubspotTicket
from services.hubspot_client import create_tickets

async def test_ticket():
    ticket = HubspotTicket(
        subject="Test Ticket Python",
        content="Testing sync function",
        hs_pipeline="0",  # correct pipeline ID
        hs_pipeline_stage="1"  # correct stage ID
    )
    result = await create_tickets(ticket)
    print(result)

asyncio.run(test_ticket())

