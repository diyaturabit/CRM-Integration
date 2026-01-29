import asyncio
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.customers import router as customer_router
from api.status import router as status_router
from api.tickets import router as ticket_router
from api.tickets import router as latest_ticket

app = FastAPI(
    title="CRM Integration"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # adjust for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(status_router, tags=["Status"])
app.include_router(customer_router, prefix="/sync_customers", tags=["Customers"])
app.include_router(ticket_router, prefix="/sync_tickets", tags=["Tickets"])
