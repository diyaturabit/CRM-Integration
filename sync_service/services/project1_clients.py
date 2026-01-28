import httpx
from services.project1_auth import get_project_token
from config import PROJECT1_URL

async def fetch_customer():
    token=await get_project_token()
    headers={
        "Authorization":f"Bearer {token}",
        "Content-Type":"application/json"
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        response=await client.get(
            f"{PROJECT1_URL}/customer/get_customer",
            headers=headers
        )
        print("Fetched")
        response.raise_for_status()
        return response.json()
    

async def fetch_tickets():
    token=await get_project_token()
    headers={
        "Authorization":f"Bearer {token}",
        "Content-Type":"application/json"
    }   

    async with httpx.AsyncClient(timeout=30.0) as client:
        response=await client.get(
            f"{PROJECT1_URL}/ticket/tickets",
            headers=headers
        )
        
        print("Tickets fetching")
        response.raise_for_status()
        return response.json()
    
async def fetch_latest_ticket():
    token=await get_project_token()
    headers={
        "Authorization":f"Bearer {token}",
        "Content-Type":"application/json"
    }   

    async with httpx.AsyncClient(timeout=30.0) as client:
        response=await client.get(
            f"{PROJECT1_URL}/ticket/tickets",
            headers=headers
        )
        response.raise_for_status()
        print("Fetching latest ticket")
        tickets=response.json().get("tickets",[])
        if not tickets:
            return None
        latest_ticket = max(tickets, key=lambda t: t["created_at"])
        return latest_ticket


async def fetch_ticket_by_id(ticket_id:int):
    token=await get_project_token()
    headers={
        "Authorization":f"Bearer {token}",
        "Content-type":"application/json"
    }
    async with httpx.AsyncClient(timeout=30.0) as client:
        response=await client.get(
            f"{PROJECT1_URL}/ticket/tickets/{ticket_id}",
            headers=headers
        )
        response.raise_for_status()
        print("Fetching ticket via id directly...")
        return response.json()

async def fetch_customer_id(customer_id:int):
    token= await get_project_token()
    headers={
        "Authorization":f"Bearer {token}",
        "Content-type":"application/json"
    }
    async with httpx.AsyncClient(timeout=30.0) as client:
        response=await client.get(
            f"{PROJECT1_URL}/customer/customers/{customer_id}",
            headers=headers
        )
        response.raise_for_status()
        print("Fetching customer via id directly...")
        return response.json()

