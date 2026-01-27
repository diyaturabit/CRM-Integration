from fastapi import FastAPI
from api.customers import router as customer_router
from api.status import router as status_router
from api.tickets import router as ticket_router

app=FastAPI(
    title="CRM Integration"
)

app.include_router(status_router)
app.include_router(customer_router,prefix="/sync_customers")
app.include_router(ticket_router,prefix="/sync_tickets")
