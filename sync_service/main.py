import asyncio
from fastapi import FastAPI

from api.customers import router as customer_router
from api.status import router as status_router
from api.tickets import router as ticket_router
# from services.ticket_sync import sync_latest_ticket
from api.tickets import router as latest_ticket

app = FastAPI(
    title="CRM Integration"
)


app.include_router(status_router, tags=["Status"])
app.include_router(customer_router, prefix="/sync_customers", tags=["Customers"])
app.include_router(ticket_router, prefix="/sync_tickets", tags=["Tickets"])
# app.include_router(latest_ticket,prefix="/sync_latest_ticket")

# async def ticket_sync_runner():
#     while True:
#         try:
#             await sync_latest_ticket()
#         except Exception as e:
#             print(f"❌ Ticket sync error: {e}")

#         await asyncio.sleep(10)  

# @app.on_event("startup")
# async def start_background_tasks():
#     asyncio.create_task(ticket_sync_runner())
