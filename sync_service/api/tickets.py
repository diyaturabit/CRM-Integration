from fastapi import APIRouter
from services.ticket_sync import sync_tickets,sync_latest_ticket,sync_ticket_byid

router=APIRouter()

@router.post("/tickets")
async def sync_tickets_endpoint():
    return await sync_tickets()


@router.post("/latest")
async def sync_latest():
    return await sync_latest_ticket()

@router.post("/id-by")
async def sync_ticket_by_id(payload:dict):
    return await sync_ticket_byid(payload)

