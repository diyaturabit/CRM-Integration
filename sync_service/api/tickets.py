from fastapi import APIRouter
from services.ticket_sync import sync_tickets

router=APIRouter()

@router.post("/tickets")
async def sync_tickets_endpoint():
    return await sync_tickets()