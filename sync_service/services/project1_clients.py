import httpx
from services.project1_auth import get_project_token
from config import PROJECT1_URL

async def _request(method: str, url: str, payload: dict | None = None):
    token = await get_project_token()
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.request(
            method,
            url,
            headers=headers,
            json=payload
        )
        response.raise_for_status()
        return response.json()

async def fetch_customer():
    print("Fetched customers")
    return await _request("GET", f"{PROJECT1_URL}/customer/get_customer")




async def create_customer(payload:dict):
    print("Creating customer in internal DB")
    return await _request("POST", f"{PROJECT1_URL}/customer/create_customer",
                          payload)


async def fetch_customer_id(customer_id: int):
    print("Fetching customer via id directly...")
    return await _request(
        "GET",
        f"{PROJECT1_URL}/customer/customers/{customer_id}"
    )


async def update_customer_id(customer_id: int, payload: dict):
    return await _request(
        "PUT",
        f"{PROJECT1_URL}/customer/update_customer/{customer_id}",
        payload
    )


async def delete_customer_id(customer_id: int):
    print("Deleting customer...")
    return await _request(
        "DELETE",
        f"{PROJECT1_URL}/customer/delete_customer/{customer_id}"
    )

async def fetch_tickets():
    print("Tickets fetching")
    return await _request("GET", f"{PROJECT1_URL}/ticket/tickets")


async def create_ticket(payload:dict):
    print("Creating tickets")
    return await _request("POST", f"{PROJECT1_URL}/ticket/create_ticket",payload)

async def fetch_ticket_by_id(ticket_id: int):
    print("Fetching ticket via id directly...")
    return await _request(
        "GET",
        f"{PROJECT1_URL}/ticket/tickets/{ticket_id}"
    )


async def update_ticket_id(ticket_id: int, payload: dict):
    return await _request(
        "PUT",
        f"{PROJECT1_URL}/ticket/update_ticket/{ticket_id}",
        payload
    )


async def delete_ticket_id(ticket_id: int):
    print("Deleting ticket...")
    return await _request(
        "DELETE",
        f"{PROJECT1_URL}/ticket/delete_ticket/{ticket_id}"
    )


async def fetch_latest_ticket():
    data = await fetch_tickets()
    tickets = data.get("tickets", [])

    if not tickets:
        return None

    return max(tickets, key=lambda t: t["created_at"])

# @router.get("/hubspot/customers")

