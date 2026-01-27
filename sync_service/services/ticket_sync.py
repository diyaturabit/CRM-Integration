import asyncio
from services.project1_clients import fetch_tickets, fetch_customer
from services.hubspot_client import create_contact, create_tickets, associate_ticket_with_contact
from core.mapper import internal_support_to_hubspot_ticket
from models.InternalTickets import InternalTickets
from models.HubspotContact import HubspotContact
from connections.redis_connection import redis
from connections.minimal_mapper import get_ticket_hubspot_id,set_ticket_mapping,get_customer_hubspot_id,set_customer_mapping


HUBSPOT_PIPELINE_ID = "0" 
HUBSPOT_STAGE_ID = "1"    

async def sync_tickets():
    tickets_data = await fetch_tickets()
    customers_data = await fetch_customer()

    tickets = tickets_data.get("tickets", [])
    customers = {c["id"]: c for c in customers_data.get("customers", [])}

    synced = []
    failed = []

    for t in tickets:
        try:
            customer = customers.get(t["customer_id"])
            if not customer:
                failed.append({"ticket": t, "error": "Customer not found"})
                continue

            contact_id = await get_customer_hubspot_id(customer["email"])
            if not contact_id:
                hubspot_customer = HubspotContact(
                    email=customer["email"],
                    firstname=customer.get("name"),
                    company=customer.get("company")
                )
                contact_resp = await create_contact(hubspot_customer)
                contact_id = contact_resp.get("id")
                await set_customer_mapping(customer["email"], contact_id)
                print(f"✅ Created contact: {customer['email']} → {contact_id}")

    
            internal_ticket = InternalTickets(
                **t,
                customer_email=customer["email"],
                customer_name=customer.get("name"),
                customer_company=customer.get("company"),
                hs_pipeline=HUBSPOT_PIPELINE_ID,
                hs_pipeline_stage=t.get("status",HUBSPOT_STAGE_ID),
                
            )
            print("DB priority:", t.get("priority"))

            ticket_id = await get_ticket_hubspot_id(internal_ticket.id)
            if ticket_id:
                print(f"Already synced ticket: {internal_ticket.id}")
                synced.append(internal_ticket.id)
                continue

            hubspot_ticket = internal_support_to_hubspot_ticket(internal_ticket)
            result = await create_tickets(hubspot_ticket)

            if not result or "id" not in result:
                raise Exception("Ticket creation failed")

            ticket_id = result["id"]

            await associate_ticket_with_contact(ticket_id, contact_id)
            print(f"✅ Ticket '{internal_ticket.title}' associated with '{customer['email']}'")


            await set_ticket_mapping(internal_ticket.id, ticket_id)
            synced.append(internal_ticket.id)

        except Exception as e:
            print(f"❌ ERROR ticket '{t.get('title')}': {e}")
            failed.append({"ticket": t, "error": str(e)})

    return {"synced": synced, "failed": failed}

async def sync_latest_ticket():
    pass

if __name__ == "__main__":
    result = asyncio.run(sync_tickets())
    print("Sync complete")
    print("Synced tickets:", result["synced"])
    print("Failed tickets:", result["failed"])
