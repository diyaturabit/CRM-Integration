from services.project1_clients import fetch_customer,fetch_customer_id,delete_customer_id,update_customer_id,create_customer
from core.mapper import internal_support_to_hubspot_customer
from connections.redis_connection import redis
from models.HubspotContact import HubspotContact
from models.InternalCustomer import InternalCustomer
from services.hubspot_client import create_contact,delete_hubspot_contact,update_hubspot_contact,fetch_hubspot_contacts
import re
from connections.minimal_mapper import get_customer_hubspot_id,set_customer_mapping
from fastapi import HTTPException

EMAIL_REGEX = r"^[\w\.-]+@[\w\.-]+\.\w+$"

def is_valid_email(email: str) -> bool:
    return re.match(EMAIL_REGEX, email) is not None

# async def create_customer_and_sync(payload: dict):
#     print("🚀 CALLED with:", payload)

#     firstname = payload.get("firstname")
#     email = payload.get("email")
#     company = payload.get("company")
#     age = payload.get("age")   # ✅ ADD THIS

#     if not firstname or not email or not age:
#         raise HTTPException(
#             status_code=400,
#             detail="firstname, email and age are required"
#         )

#     if not is_valid_email(email):
#         raise HTTPException(status_code=400, detail="Invalid email format")

#     # 1️⃣ Create INTERNAL customer
#     internal_resp = await create_customer({
#         "name": firstname,
#         "email": email,
#         "company": company,
#         "age": age   # ✅ Now this works
#     })

#     print("Internal Response:", internal_resp)

#     internal_customer_id = internal_resp.get("customer_id")

#     # 2️⃣ Create HubSpot contact
#     hubspot_contact = HubspotContact(
#         email=email,
#         firstname=firstname,
#         company=company
#     )

#     hs_resp = await create_contact(hubspot_contact)

#     print("HubSpot Response:", hs_resp)

#     return {
#         "status": "success",
#         "internal_customer_id": internal_customer_id,
#         "hubspot_contact_id": hs_resp.get("id")
#     }




async def create_customer_and_sync(payload: dict):
    """
    1️⃣ Creates customer in Project 1 DB
    2️⃣ Creates contact in HubSpot
    3️⃣ Returns both IDs
    """

    # 🔹 Step 1: Store in internal DB
    db_response = await create_customer(payload)

    if not db_response or "customer_id" not in db_response:
        raise Exception("Failed to create customer in database")

    customer_id = db_response["customer_id"]

    # 🔹 Step 2: Create contact in HubSpot
    hubspot_customer = HubspotContact(
        email=payload["email"],
        firstname=payload["name"],
        company=payload["company"]
    )

    hubspot_response = await create_contact(hubspot_customer)
    hubspot_contact_id = hubspot_response.get("id")
    await set_customer_mapping(customer_id, hubspot_contact_id)
    value = redis.get(f"customer:{customer_id}")
    print("Stored mapping:", value)




    return {
        "status": "created_and_synced",
        "customer_id": customer_id,
        "hubspot_contact_id": hubspot_contact_id
    }


async def sync_customer():
    data = await fetch_customer()
    customers = data["customers"]

    synced = []
    failed = []

    for cust in customers:
        try:
            if not is_valid_email(cust["email"]):
                raise ValueError("Invalid email format")
            
            internal_cust = InternalCustomer(**cust)
            hubspot_id=await get_customer_hubspot_id(internal_cust.email)
            if hubspot_id:
                print("Already synced:", internal_cust.email)
                continue

            # print("Create_contact called for:", internal_cust.email)
            # print("Create_contact called for:", internal_cust.company)

            hubspot_customer = internal_support_to_hubspot_customer(internal_cust)
            result = await create_contact(hubspot_customer)

            await set_customer_mapping(internal_cust.email,result["id"])
            synced.append(internal_cust.email)

        except Exception as e:
            print("ERROR:", internal_cust.email, str(e))
            failed.append({
                "customer": cust,
                "error": str(e)
            })

    return {
        "synced": synced,
        "failed": failed
    }

async def customer_by_id(customer: dict):
    customer_id = customer.get("customer_id")
    if not customer_id:
        return {"status": 400, "detail": "customer id required"}

    resp = await fetch_customer_id(customer_id)
    print(f"Response",resp)
    customer_data = resp.get("customer")
    print("fetch_customer_id response:", customer_data)


    if not customer_data:
        raise Exception("Customer not found")

    if not is_valid_email(customer_data.get("email")):
        raise ValueError("Invalid email format")

    internal_cust = InternalCustomer(**customer_data)

    hubspot_id = await get_customer_hubspot_id(internal_cust.email)
    if hubspot_id:
        return {"status": "already_synced"}

    hubspot_customer = internal_support_to_hubspot_customer(internal_cust)
    result = await create_contact(hubspot_customer)

    await set_customer_mapping(internal_cust.email, result["id"])

    return {
        "status": "synced",
        "email": internal_cust.email
    }

async def delete_customer(customer: dict):
    print("Calling customer function")
    customer_id = customer.get("customer_id")
    if not customer_id:
        return {"status": 400, "detail": "customer id is required"}

    # 1️⃣ fetch customer BEFORE deleting
    customer_data = await fetch_customer_id(customer_id)
    customer=customer_data.get("customer")
    # if not customer:
    #     raise HTTPException(status_code=404, detail="Customer not found")
    email = customer["email"]

   
    hubspot_id = await get_customer_hubspot_id(email)
    if hubspot_id:
        await delete_hubspot_contact(hubspot_id)
        redis.delete(f"Customer:{email}")

    await delete_customer_id(customer_id)

    return {
        "status": "deleted",
        "email": email,
        "hubspot_deleted": bool(hubspot_id)
    }



async def update_customer(customer: dict):
    customer_id = customer.get("customer_id")
    if not customer_id:
        return {"status": 400, "detail": "customer id required"}

    await update_customer_id(customer_id, customer)

    resp = await fetch_customer_id(customer_id)
    customer_data = resp.get("customer")
    print("Customer Update:",customer_data)
    if not customer_data:
        raise Exception("Customer not found")

    internal_cust = InternalCustomer(**customer_data)
    email = internal_cust.email
    print("Email",email)
    hubspot_id = await get_customer_hubspot_id(email)
    print("HUBSPOT ID :",hubspot_id)
    if hubspot_id:
        hubspot_payload = {
            "properties": internal_support_to_hubspot_customer(internal_cust).__dict__
        }
        await update_hubspot_contact(hubspot_id, hubspot_payload)
        print("Hubspot payload:",hubspot_payload)

    return {
        "status": "updated",
        "customer_id": customer_id,
        "hubspot_updated": bool(hubspot_id)
    }



async def create_customer_directly(payload:dict):
    hubspot_contact=HubspotContact(
        email=payload.get("email"),
        firstname=payload.get("name"),  
        company=payload.get("company"))
    result=await create_contact(hubspot_contact)
    print("Results:",result)
    return {
        "status":"created or existing",
        "hubspot_id":result["id"]
    }

async def get_hubspot_customers():
    contacts = await fetch_hubspot_contacts()

    return [
        {
            "id": c["id"],
            "email": c["properties"].get("email"),
            "name": c["properties"].get("firstname")
        }
        for c in contacts
        if c["properties"].get("email")
    ]

async def view_customers_endpoint():
    customers_resp = await fetch_customer()

    formatted_customers = []

    for customer in customers_resp.get("customers", []):
        formatted_customers.append({
            "id": customer.get("id"),
            "name": customer.get("name"),
            "email": customer.get("email"),
            "company": customer.get("company"),
            "age":customer.get("age")
        })

    return {
        "customers": formatted_customers
    }
