from fastapi import APIRouter,HTTPException
from services.customer_sync import sync_customer,customer_by_id,delete_customer,update_customer,create_customer_directly,get_hubspot_customers,view_customers_endpoint,create_customer_and_sync
from models.HubspotContact import HubspotContact
router=APIRouter()

@router.post("/customers")
async def sync_customers_endpoint():
    return await sync_customer()

@router.get("/get_customers")
async def get_customers_endpoint():
    return await view_customers_endpoint()

# @router.post("/crea_customers")
# async def customer_create(request: HubspotContact):
#     return await create_customer_and_sync(request.dict())
# @router.post("/crea_customers")
# async def customer_create(request: HubspotContact):
#     return await create_customer_and_sync(request.model_dump())

@router.post("/crea_customers")
async def create_customer_sync(payload: dict):
    return await create_customer_and_sync(payload)



@router.post("/create_customers")
async def sync_customers_directly(payload:dict):
    return await create_customer_directly(payload)

@router.get("/hubspot/customers")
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