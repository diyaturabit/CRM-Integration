import httpx
from config import HUBSPOT_TOKEN
from models.HubspotContact import HubspotContact
from models.HubspotTickets import HubspotTicket

HUBSPOT_URL_CONTACTS="https://api.hubapi.com/crm/v3/objects/contacts"

# HUBSPOT_URL_TICKETS="https://api.hubapi.com/crm/v3/objects/tickets"

async def create_contact(customer: HubspotContact):
    headers = {
        "Authorization": f"Bearer {HUBSPOT_TOKEN}",
        "Content-Type": "application/json"
    }

    payload = {
        "properties": customer.dict(exclude_none=True)
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            HUBSPOT_URL_CONTACTS,
            json=payload,
            headers=headers
        )

    if response.status_code == 409:
        print("ℹ️ Contact already exists, fetching ID")

        search_payload = {
            "filterGroups": [{
                "filters": [{
                    "propertyName": "email",
                    "operator": "EQ",
                    "value": customer.email
                }]
            }],
            "limit": 1
        }

        async with httpx.AsyncClient(timeout=30) as client:
            search = await client.post(
                f"{HUBSPOT_URL_CONTACTS}/search",
                json=search_payload,
                headers=headers
            )

        search.raise_for_status()
        results = search.json().get("results", [])
        return {"id": results[0]["id"]}

    response.raise_for_status()
    return response.json()


async def create_tickets(ticket):
    url = "https://api.hubapi.com/crm/v3/objects/tickets"
    headers = {
        "Authorization": f"Bearer {HUBSPOT_TOKEN}",
        "Content-Type": "application/json"
    }
    payload = {
        "properties": {
            "subject": ticket.subject,
            "content": ticket.content,
            "hs_pipeline": ticket.hs_pipeline,
            "hs_pipeline_stage": ticket.hs_pipeline_stage,
            "hs_ticket_priority": ticket.hs_ticket_priority,
            "internal_ticket_id": ticket.internal_ticket_id
        }
    }
   
    
    async with httpx.AsyncClient() as client:
        response = await client.post(url, json=payload, headers=headers)
    print("🚀 HubSpot Ticket Payload:", payload)

    

    # print("📩 HubSpot response:", response.text)
    response.raise_for_status()
    print(f"✅ HubSpot ticket created: {ticket.subject}")
    return response.json()

    


async def associate_ticket_with_contact(ticket_id: str, contact_id: str):
    
    url = f"https://api.hubapi.com/crm/v3/objects/tickets/{ticket_id}/associations/contacts/{contact_id}/16"

    headers = {
        "Authorization": f"Bearer {HUBSPOT_TOKEN}",
        "Content-Type": "application/json"
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.put(url, headers=headers)

    try:
        response.raise_for_status()
        print(f"✅ Ticket {ticket_id} associated with contact {contact_id}")
    except httpx.HTTPStatusError as e:
        print(f"❌ Failed to associate ticket: {e.response.status_code} - {e.response.text}")
        raise



async def get_ticket_if_exists(internal_ticket_id: str):
    url = "https://api.hubapi.com/crm/v3/objects/tickets/search"
    payload = {
        "filterGroups": [{
            "filters": [{
                "propertyName": "internal_ticket_id",
                "operator": "EQ",
                "value": internal_ticket_id
            }]
        }]
    }

    headers = {
        "Authorization": f"Bearer {HUBSPOT_TOKEN}",
        "Content-Type": "application/json"
    }

    async with httpx.AsyncClient() as client:
        res = await client.post(url, json=payload, headers=headers)

    res.raise_for_status()
    results = res.json().get("results", [])
    return results[0]["id"] if results else None


import httpx
from config import HUBSPOT_TOKEN

HUBSPOT_URL_CONTACTS = "https://api.hubapi.com/crm/v3/objects/contacts"

async def update_contact_properties(email: str, properties: dict):
    """Update contact by email"""
    # First, search for contact by email
    search_url = f"{HUBSPOT_URL_CONTACTS}/search"
    headers = {"Authorization": f"Bearer {HUBSPOT_TOKEN}", "Content-Type": "application/json"}
    payload = {"filterGroups":[{"filters":[{"propertyName":"email","operator":"EQ","value":email}]}],"properties":["email"],"limit":1}

    async with httpx.AsyncClient() as client:
        search_resp = await client.post(search_url, json=payload, headers=headers)
        search_resp.raise_for_status()
        results = search_resp.json().get("results")
        if not results:
            raise Exception(f"Contact not found for email {email}")

        contact_id = results[0]["id"]

        # Update contact properties
        update_url = f"{HUBSPOT_URL_CONTACTS}/{contact_id}"
        update_payload = {"properties": properties}
        update_resp = await client.patch(update_url, json=update_payload, headers=headers)
        update_resp.raise_for_status()
        return update_resp.json()
