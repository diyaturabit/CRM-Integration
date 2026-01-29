from fastapi import APIRouter
from services.customer_sync import sync_customer,customer_by_id,delete_customer,update_customer

router=APIRouter()

@router.post("/customers")
async def sync_customers_endpoint():
    return await sync_customer()

@router.post("/by-id")
async def sync_customers_byid(payload:dict):
    return await customer_by_id(payload)

@router.delete("/delete_customer")
async def delete_customer_byid(payload:dict):
    return await delete_customer(payload)

@router.put("/update_customer")
async def update_customer_byid(payload:dict):
    return await update_customer(payload)