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
    
