import httpx
from config import HUBSPOT_TOKEN
from models.HubspotContact import HubspotContact
from models.HubspotTickets import HubspotTicket

HUBSPOT_URL_CONTACTS="https://api.hubapi.com/crm/v3/objects/contacts"

HUBSPOT_URL_TICKETS="https://api.hubapi.com/crm/v3/objects/tickets"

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
            HUBSPOT_URL_CONTACTS,
            json=payload,
            headers=headers
        )
    print("Hubspot called")
    response.raise_for_status()
    return response.json()


async def create_tickets(ticket: HubspotTicket):
    headers = {
        "Authorization": f"Bearer {HUBSPOT_TOKEN}",
        "Content-Type": "application/json"
    }
    payload = {
        "properties": ticket.dict(exclude_none=True)
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            HUBSPOT_URL_TICKETS,
            json=payload,
            headers=headers
        )

    try:
        response.raise_for_status()
    except httpx.HTTPStatusError as e:
        print("HubSpot Ticket Create Error:", e.response.status_code, e.response.text)
        raise

    return response.json()

async def associate_ticket_with_contact(ticket_id: str, contact_id: str):
    url = f"https://api.hubapi.com/crm/v4/objects/tickets/{ticket_id}/associations/contacts/{contact_id}/ticket_to_contact"

    headers = {
        "Authorization": f"Bearer {HUBSPOT_TOKEN}",
        "Content-Type": "application/json"
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        # In v4 API you can pass empty PUT body
        response = await client.put(url, headers=headers, json={})

    try:
        response.raise_for_status()
        print(f"Associated ticket {ticket_id} with contact {contact_id}")
    except httpx.HTTPStatusError as e:
        print("Association failed:", e.response.status_code, e.response.text)
        raise
