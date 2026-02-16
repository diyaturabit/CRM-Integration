import asyncio
from services.project1_clients import fetch_tickets, fetch_customer,fetch_latest_ticket,fetch_ticket_by_id,delete_ticket_id,fetch_customer_id,update_ticket_id,create_ticket
from services.hubspot_client import create_contact, create_tickets, associate_ticket_with_contact,delete_hubspot_ticket,update_hubspot_ticket,fetch_hubspot_contacts
from core.mapper import internal_support_to_hubspot_ticket
from models.InternalTickets import InternalTickets
from models.HubspotTickets import HubspotTicket
from models.HubspotContact import HubspotContact
from connections.redis_connection import redis
from connections.minimal_mapper import get_ticket_hubspot_id,set_ticket_mapping,get_customer_hubspot_id,set_customer_mapping
from fastapi import HTTPException
import uuid

HUBSPOT_PIPELINE_ID = "0" 
HUBSPOT_STAGE_ID = "1"    

def build_internal_ticket_for_single_id(ticket: dict, customer: dict) -> InternalTickets:
    return InternalTickets(
        id=ticket["id"],
        title=ticket.get("title"),
        description=ticket.get("description"),
        status=ticket.get("status"),
        priority=ticket.get("priority"),
        customer_id=ticket["customer_id"],
        customer_email=customer["email"],
        customer_name=customer.get("name"),
        customer_company=customer.get("company"),

        hs_pipeline=HUBSPOT_PIPELINE_ID,
        hs_pipeline_stage=ticket.get("status", HUBSPOT_STAGE_ID),
    )


async def get_customer_by_email(email: str):
    customers = await fetch_customer()
    for c in customers.get("customers", []):
        if c.get("email") == email:
            return c
    return None

# from database_connectivity.connectivity import execute_query
# import mysql.connector
# async def get_customer_by_email(email: str):
#     sql = "SELECT * FROM customers WHERE email = %s LIMIT 1"
#     result = await execute_query(sql, (email,))
    
#     if result:
#         return result[0]
#     return None

async def create_ticket_and_sync(payload: dict):

    print("🚀 create_ticket_and_sync CALLED with payload:", payload)

    email = payload.get("email")
    title = payload.get("title")
    description = payload.get("description")

    if not email or not title:
        raise HTTPException(status_code=400, detail="email and title required")

    priority = payload.get("priority", "Low").capitalize()
    if priority not in {"Low", "Medium", "High"}:
        priority = "Low"

    # 🔹 Get customer
    customer = await get_customer_by_email(email)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    customer_id = customer["id"]

    # 🔹 Get HubSpot Contact ID from Redis (FIXED)
    contact_id = await get_customer_hubspot_id(customer_id)
    print("Contact id:", contact_id)

    if not contact_id:
        raise HTTPException(status_code=404, detail="HubSpot contact not found")

    # 🔹 Now create DB ticket (after validation)
    db_resp = await create_ticket({
        "title": title,
        "description": description,
        "priority": priority,
        "customer_id": customer_id
    })

    db_ticket_id = db_resp["ticket_id"]
    print("db_ticket_id:", db_ticket_id)

    # 🔹 Create HubSpot ticket
    internal_ticket_id = str(uuid.uuid4())

    hubspot_ticket = HubspotTicket(
        subject=title,
        content=description,
        hs_ticket_priority=priority.upper(),
        hs_pipeline=HUBSPOT_PIPELINE_ID,
        hs_pipeline_stage=HUBSPOT_STAGE_ID,
        internal_ticket_id=internal_ticket_id
    )

    hs_resp = await create_tickets(hubspot_ticket)
    hubspot_ticket_id = hs_resp["id"]

    await associate_ticket_with_contact(hubspot_ticket_id, contact_id)
    await set_ticket_mapping(db_ticket_id, hubspot_ticket_id)

    return {
        "status": "success",
        "internal_ticket_db_id": db_ticket_id,
        "hubspot_ticket_id": hubspot_ticket_id
    }


async def sync_single_ticket(ticket: dict, customer_map: dict,is_single_id=False):
    customer = customer_map.get(ticket["customer_id"])
    if not customer:
        raise Exception("Customer not found")

    customer_email = customer["email"]

    contact_id = await get_customer_hubspot_id(customer_email)
    if not contact_id:
        contact = await create_contact(
            HubspotContact(
                email=customer_email,
                firstname=customer.get("name"),
                company=customer.get("company"),
            )
        )
        contact_id = contact["id"]
        await set_customer_mapping(customer_email, contact_id)
    if is_single_id:
        internal_ticket=build_internal_ticket_for_single_id(ticket,customer)
    else:
        internal_ticket = InternalTickets(
            **ticket,
            customer_email=customer_email,
            customer_name=customer.get("name"),
            customer_company=customer.get("company"),
            hs_pipeline=HUBSPOT_PIPELINE_ID,
            hs_pipeline_stage=ticket.get("status", HUBSPOT_STAGE_ID),
        )

    if await get_ticket_hubspot_id(internal_ticket.id):
        return "already_synced"

    hubspot_ticket = internal_support_to_hubspot_ticket(internal_ticket)
    result = await create_tickets(hubspot_ticket)

    hs_ticket_id = result["id"]
    await associate_ticket_with_contact(hs_ticket_id, contact_id)
    await set_ticket_mapping(internal_ticket.id, hs_ticket_id)

    return "synced"

async def sync_tickets():
    tickets_resp = await fetch_tickets()
    customers_resp = await fetch_customer()

    customer_map = {c["id"]: c for c in customers_resp.get("customers", [])}

    synced, failed = [], []

    for ticket in tickets_resp.get("tickets", []):
        try:
            status = await sync_single_ticket(ticket, customer_map)
            if status == "synced":
                synced.append(ticket["id"])
        except Exception as e:
            failed.append({"ticket": ticket["id"], "error": str(e)})

    return {"synced": synced, "failed": failed}


async def sync_ticket_byid(ticket:dict):

    ticket_id=ticket.get("ticket_id")
    if not ticket:
        return {
            "status_code":400,
            "detail":"ticket_id is required"
        }
    fetch_data=await fetch_ticket_by_id(ticket_id)
    customer_fetch= await fetch_customer()
    customer_map = {c["id"]: c for c in customer_fetch.get("customers", [])}
    result=await sync_single_ticket(fetch_data,customer_map,is_single_id=True)
    return {
        "status":result
    }
    
async def sync_latest_ticket():
    try:
        ticket = await fetch_latest_ticket()
        if not ticket:
            return {"status": "no_new_ticket"}

        redis_key = f"Ticket:{ticket['id']}"
        if redis.exists(redis_key):
            return {"status": "already_synced"}

        customers_resp = await fetch_customer()
        customer_map = {c["id"]: c for c in customers_resp.get("customers", [])}

        await sync_single_ticket(ticket, customer_map)

        redis.set(redis_key, "synced")
        return {"status": "ticket_synced"}

    except Exception as e:
        return {"status": "error", "message": str(e)}

# async def ticket_delete(ticket:dict):
#         ticket_id=ticket.get("ticket_id")
#         if not ticket_id:
#             return {"status": 400, "detail": "ticket id is required"}
        
#         ticket_data=await fetch_ticket_by_id(ticket_id)
        
#         # customer_data = await fetch_ticket_by_id(ticket_id)
#         ticket=ticket_data.get("ticket")
#         if not ticket:
#             raise HTTPException(status_code=404, detail="Ticket not found")
#         # email = customer["email"]
#         hubspot_id= await get_ticket_hubspot_id(ticket_id)
#         if hubspot_id:
#             await delete_hubspot_ticket(hubspot_id)
#             redis.delete(f"Ticket:{ticket_id}")
#         await delete_ticket_id(ticket_id)
#         return {
#             "status": "deleted",
#             "ticket_id": ticket_id,
#             "hubspot_deleted": bool(hubspot_id)
#     }


async def ticket_delete(ticket_id: int):

    # 1️⃣ Check if ticket exists
    ticket_data = await fetch_ticket_by_id(ticket_id)
    print("Ticket data response:", ticket_data)
    ticket = ticket_data.get("ticket")
    print(f"Ticket for deletion:",ticket)

    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    hubspot_id = await get_ticket_hubspot_id(ticket_id)

    await delete_ticket_id(ticket_id)

    if hubspot_id:
        await delete_hubspot_ticket(hubspot_id)
    # 2️⃣ Delete from DB first (source of truth)
    await delete_ticket_id(ticket_id)

    # 3️⃣ Delete from HubSpot
    hubspot_deleted = False
    hubspot_id = await get_ticket_hubspot_id(ticket_id)
    print(f"Hubspot id :",hubspot_id)

    if hubspot_id:
        await delete_hubspot_ticket(hubspot_id)
        hubspot_deleted = True

    # 4️⃣ Clear Redis
    redis.delete(f"Ticket:{ticket_id}")

    return {
        "status": "deleted",
        "ticket_id": ticket_id,
        "hubspot_deleted": hubspot_deleted,
        "database_deleted": True
    }




async def update_ticket(ticket: dict):
    ticket_id = ticket.get("ticket_id")
    if not ticket_id:
        return {"status": 400, "detail": "ticket id required"}

  
    await update_ticket_id(ticket_id, ticket)

    ticket_data = await fetch_ticket_by_id(ticket_id)
    print("Ticket_data:", ticket_data)

    if not ticket_data:
        return {
            "status": "updated_internal_only",
            "hubspot_updated": False
        }


    ticket_data.setdefault("customer_company", "")

   
    internal_ticket = InternalTickets(**ticket_data)

    hubspot_ticket_id = await get_ticket_hubspot_id(ticket_id)
    print("HubSpot ID:", hubspot_ticket_id)


    if hubspot_ticket_id:
        hubspot_payload = {
            "properties": internal_support_to_hubspot_ticket(internal_ticket).__dict__
        }
        print("HubSpot Payload:", hubspot_payload)
        await update_hubspot_ticket(hubspot_ticket_id, hubspot_payload)

    return {
        "status": "updated",
        "ticket_id": ticket_id,
        "hubspot_updated": bool(hubspot_ticket_id)
    }


async def create_ticket_directly(payload: dict):
    email = payload.get("email")
    title = payload.get("title")
    description = payload.get("description")
    priority = payload.get("priority", "LOW")

    if not email:
        raise ValueError("Email is required")

    if not title:
        raise ValueError("Ticket title is required")

    priority = priority.upper()
    if priority not in {"LOW", "MEDIUM", "HIGH"}:
        priority = "LOW"

    contact_id = await get_customer_hubspot_id(email)
    if not contact_id:
        raise Exception(f"HubSpot contact not found for email: {email}")


    ticket = HubspotTicket(
        subject=payload.get("title"),
        content=payload.get("description"),
        hs_ticket_priority=payload.get("priority", "LOW"),
        hs_pipeline="0",                    
        hs_pipeline_stage=HUBSPOT_STAGE_ID, 
        internal_ticket_id=str(uuid.uuid4()) 
)
    ticket_resp = await create_tickets(ticket)
    ticket_id = ticket_resp["id"]


    await associate_ticket_with_contact(ticket_id, contact_id)

    return {
        "status": "ticket created",
        "ticket_id": ticket_id,
        "contact_id": contact_id
    }

def contacts_for_dropdown(contacts):
    dropdown = {}

    for c in contacts:
        props = c.get("properties", {})
        email = props.get("email")
        if not email:
            continue

        label = (
            f"{props.get('firstname', '')} "
            f"({email})"
        ).strip()

        dropdown[label] = c["id"]

    return dropdown



async def view_tickets_endpoint():
    tickets_resp = await fetch_tickets()
    customers_resp = await fetch_customer()

    customer_map = {c["id"]: c for c in customers_resp.get("customers", [])}

    # Format tickets without syncing
    formatted_tickets = []
    for ticket in tickets_resp.get("tickets", []):
        customer = customer_map.get(ticket.get("customer_id"))
        formatted_tickets.append({
            "id": ticket["id"],
            "title": ticket["title"],
            "priority": ticket["priority"],
            "status": ticket["status"],
            "customer_name": customer["name"] if customer else "Unknown",
            "created_at":ticket["created_at"],
            "customer_email":customer["email"]
        })

    return {"tickets": formatted_tickets}
