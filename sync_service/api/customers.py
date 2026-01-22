from fastapi import APIRouter
from services.customer_sync import sync_customer

router=APIRouter()

@router.post("/customers")
async def sync_customers_endpoint():
    return await sync_customer()