from fastapi import APIRouter
from services.ticket_sync import sync_tickets,sync_latest_ticket,sync_ticket_byid,ticket_delete,update_ticket,create_ticket_directly,create_ticket_and_sync,view_tickets_endpoint
from models.HubspotTickets import CreateTicketRequest

router=APIRouter()

@router.post("/tickets")
async def sync_tickets_endpoint():
    return await sync_tickets()

@router.get("/tickets_get")
async def sync_tickets_endpoint():
    return await view_tickets_endpoint()


@router.post("/create_ticketdirectly")
async def create_ticket_direc(payload:dict):
    return await create_ticket_directly(payload)

@router.post("/create_tickets")
async def create_ticket_endpoint(request: CreateTicketRequest):
    payload = request.payload.dict()
    return await create_ticket_and_sync(payload=payload)

@router.post("/latest")
async def sync_latest():
    return await sync_latest_ticket()

@router.post("/id-by")
async def sync_ticket_by_id(payload:dict):
    return await sync_ticket_byid(payload)

@router.delete("/ticket_delete/{ticket_id}")
async def delete_ticket_byid(ticket_id: int):
    return await ticket_delete(ticket_id)

@router.put("/update_ticket")
async def update_ticket_byid(payload:dict):
    return await update_ticket(payload)