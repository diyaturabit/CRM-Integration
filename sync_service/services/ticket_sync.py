import asyncio
from services.project1_clients import fetch_tickets, fetch_customer,fetch_latest_ticket,fetch_ticket_by_id
from services.hubspot_client import create_contact, create_tickets, associate_ticket_with_contact
from core.mapper import internal_support_to_hubspot_ticket
from models.InternalTickets import InternalTickets
from models.HubspotContact import HubspotContact
from connections.redis_connection import redis
from connections.minimal_mapper import get_ticket_hubspot_id,set_ticket_mapping,get_customer_hubspot_id,set_customer_mapping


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




if __name__ == "__main__":
    result = asyncio.run(sync_tickets())
    print("Sync complete")
    print("Synced tickets:", result["synced"])
    print("Failed tickets:", result["failed"])
