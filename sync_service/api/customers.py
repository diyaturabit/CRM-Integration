from fastapi import APIRouter,HTTPException
from services.customer_sync import sync_customer,customer_by_id,delete_customer,update_customer,create_customer_directly,get_hubspot_customers

router=APIRouter()

@router.post("/customers")
async def sync_customers_endpoint():
    return await sync_customer()

@router.post("/create_customers")
async def sync_customers_directly(payload:dict):
    return await create_customer_directly(payload)

@router.post("/hubspot/customers")
async def hubspot_customers():
    return await get_hubspot_customers()

@router.post("/by-id")
async def sync_customers_byid(payload:dict):
    try:
        return await customer_by_id(payload)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
@router.delete("/delete_customer")
async def delete_customer_byid(payload:dict):
    return await delete_customer(payload)

@router.put("/update_customer")
async def update_customer_byid(payload:dict):
    return await update_customer(payload)