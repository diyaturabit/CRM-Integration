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

# @app.get("/status")
# def checking():
#     return {"status":"OK"}


# @app.get("/sync/customers")
# async def fetch_customer():
#     try:
#         async with httpx.AsyncClient(timeout=30.0) as client:
#             response = await client.get(
#                 "http://localhost:5000/customer/get_customer"
#             )

        
#         if response.status_code != 200:
#             raise HTTPException(
#                 status_code=response.status_code,
#                 detail="Customer service failed"
#             )
#         seen_email=set()
#         data = response.json()
#         customers = data.get("customers", []) 

#         valid_customers = []
#         skipped_customers = []

#         for cust in customers:
#             try:
#                 cust_obj = InternalCustomer(**cust)
#                 if cust_obj.email in seen_email:
#                     raise ValueError("Duplicate Email")
#                 seen_email.add(cust_obj.email)
#                 valid_customers.append(cust_obj)

#             except ValidationError as e:
               
#                 skipped_customers.append({
#                     "customer": cust,
#                     "error": str(e)
#                 })
#                 continue

#         return {
#             "total_received": len(customers),
#             "valid_customers": valid_customers,
#             "skipped_customers": skipped_customers
#         }

#     except httpx.ConnectError:
#         raise HTTPException(
#             status_code=503,
#             detail="Customer service not reachable"
#         )

#     except httpx.ReadTimeout:
#         raise HTTPException(
#             status_code=504,
#             detail="Customer service timeout"
#         )

