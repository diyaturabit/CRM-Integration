import httpx
from config import HUBSPOT_TOKEN
from models.HubspotContact import HubspotContact
from models.HubspotTickets import HubspotTicket

HUBSPOT_URL_CONTACTS="https://api.hubapi.com/crm/v3/objects/contacts"

HUBSPOT_URL_TICKETS="https://api.hubapi.com/crm/v3/objects/tickets"

headers = {
        "Authorization": f"Bearer {HUBSPOT_TOKEN}",
        "Content-Type": "application/json"
    }

# async def create_contact(customer: HubspotContact):
    
#     payload = {
#         "properties": customer.dict(exclude_none=True)
#     }

#     async with httpx.AsyncClient(timeout=30.0) as client:
#         response = await client.post(
#             HUBSPOT_URL_CONTACTS,
#             json=payload,
#             headers=headers
#         )

#     if response.status_code == 409:
#         print("ℹ️ Contact already exists, fetching ID")

#         search_payload = {
#             "filterGroups": [{
#                 "filters": [{
#                     "propertyName": "email",
#                     "operator": "EQ",
#                     "value": customer.email
#                 }]
#             }],
#             "limit": 1
#         }
#         async with httpx.AsyncClient(timeout=30) as client:
#             search = await client.post(
#                 f"{HUBSPOT_URL_CONTACTS}/search",
#                 json=search_payload,
#                 headers=headers
#             )

#         search.raise_for_status()
#         results = search.json().get("results", [])
#         return {"id": results[0]["id"]}

#     response.raise_for_status()
#     return response.json()

async def create_contact(customer: HubspotContact):

    payload = {
        "properties": customer.dict(exclude_none=True)
    }

    print("Sending to HubSpot:", payload)

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            HUBSPOT_URL_CONTACTS,
            json=payload,
            headers=headers
        )

    print("HubSpot Status:", response.status_code)
    print("HubSpot Response:", response.text)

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

        print("Search Response:", search.text)
        search.raise_for_status()
        results = search.json().get("results", [])
        return {"id": results[0]["id"]}

    response.raise_for_status()
    return response.json()


async def create_tickets(ticket:HubspotTicket):   
    payload={
        "properties" : ticket.dict(exclude_none=True)
    }
    async with httpx.AsyncClient() as client:
        response = await client.post(HUBSPOT_URL_TICKETS, json=payload, headers=headers)

    print("🚀 HubSpot Ticket Payload:", payload)

    # print("📩 HubSpot response:", response.text)
    response.raise_for_status()
    print(f"✅ HubSpot ticket created: {ticket.subject}")
    return response.json()

async def associate_ticket_with_contact(ticket_id: str, contact_id: str):
    
    url = f"https://api.hubapi.com/crm/v3/objects/tickets/{ticket_id}/associations/contacts/{contact_id}/16"

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.put(url, headers=headers)

    try:
        response.raise_for_status()
        print(f"✅ Ticket {ticket_id} associated with contact {contact_id}")
    except httpx.HTTPStatusError as e:
        print(f"❌ Failed to associate ticket: {e.response.status_code} - {e.response.text}")
        raise

# async def get_ticket_if_exists(internal_ticket_id: str):
#     url = "https://api.hubapi.com/crm/v3/objects/tickets/search"
#     payload = {
#         "filterGroups": [{
#             "filters": [{
#                 "propertyName": "internal_ticket_id",
#                 "operator": "EQ",
#                 "value": internal_ticket_id
#             }]
#         }]
#     }

#     async with httpx.AsyncClient() as client:
#         res = await client.post(url, json=payload, headers=headers)

#     res.raise_for_status()
#     results = res.json().get("results", [])
#     return results[0]["id"] if results else None

# async def update_contact_properties(email: str, properties: dict):
#     """Update contact by email"""
#     search_url = f"{HUBSPOT_URL_CONTACTS}/search"
#     payload = {"filterGroups":[{"filters":[{"propertyName":"email","operator":"EQ","value":email}]}],"properties":["email"],"limit":1}

#     async with httpx.AsyncClient() as client:
#         search_resp = await client.post(search_url, json=payload, headers=headers)
#         search_resp.raise_for_status()
#         results = search_resp.json().get("results")
#         if not results:
#             raise Exception(f"Contact not found for email {email}")

#         contact_id = results[0]["id"]
#         update_url = f"{HUBSPOT_URL_CONTACTS}/{contact_id}"
#         update_payload = {"properties": properties}
#         update_resp = await client.patch(update_url, json=update_payload, headers=headers)
#         update_resp.raise_for_status()
#         return update_resp.json()

async def delete_hubspot_contact(hubspot_id: str):
    url = f"https://api.hubapi.com/crm/v3/objects/contacts/{hubspot_id}"
    # token=await get_project_token()
    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.delete(url, headers=headers)
        print("Deleteting customer...")
        if resp.status_code == 404:
            print("HubSpot contact already deleted")
            return

        resp.raise_for_status()
       
async def delete_hubspot_ticket(hubspot_id: str):
    url = f"https://api.hubapi.com/crm/v3/objects/tickets/{hubspot_id}"

    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.delete(url, headers=headers)
        print("Delete ticket...")
        if resp.status_code == 404:
            print("HubSpot ticket already deleted")
            return

        resp.raise_for_status()
       

async def update_hubspot_contact(hubspot_id: str, payload: dict):
    url = f"https://api.hubapi.com/crm/v3/objects/contacts/{hubspot_id}"

    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.patch(url, headers=headers, json=payload)
        resp.raise_for_status()
        return resp.json()


async def update_hubspot_ticket(hubspot_id: str, payload: dict):
    url = f"https://api.hubapi.com/crm/v3/objects/tickets/{hubspot_id}"

    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.patch(url, headers=headers, json=payload)
        resp.raise_for_status()
        return resp.json()

async def fetch_hubspot_contacts():
    params = {
        "limit": 100,
        "properties": ["email", "firstname"]
    }

    async with httpx.AsyncClient(timeout=30) as client:
        res = await client.get(
            HUBSPOT_URL_CONTACTS,
            headers=headers,
            params=params
        )

    res.raise_for_status()
    return res.json().get("results", [])

async def create_ticket_directly(subject: str, description: str, priority: str):
    payload = {
        "properties": {
            "subject": subject,
            "content": description,
            "hs_ticket_priority": priority
        }
    }

    async with httpx.AsyncClient(timeout=30) as client:
        res = await client.post(
            HUBSPOT_URL_TICKETS,
            headers=headers,
            json=payload
        )

    res.raise_for_status()
    return res.json()["id"]

async def get_contact_id_by_email(email: str):
    payload = {
        "filterGroups": [{
            "filters": [{
                "propertyName": "email",
                "operator": "EQ",
                "value": email
            }]
        }],
        "limit": 1
    }

    async with httpx.AsyncClient(timeout=30) as client:
        res = await client.post(
            f"{HUBSPOT_URL_CONTACTS}/search",
            headers=headers,
            json=payload
        )

    res.raise_for_status()
    results = res.json().get("results", [])
    return results[0]["id"] if results else None

