from fastapi import APIRouter
from services.customer_sync import sync_customer,customer_by_id

router=APIRouter()

@router.post("/customers")
async def sync_customers_endpoint():
    return await sync_customer()

@router.post("/by-id")
async def sync_customers_byid(payload:dict):
    return await customer_by_id(payload)