import asyncio
from services.project1_clients import fetch_tickets, fetch_customer
from services.hubspot_client import create_contact, create_tickets, associate_ticket_with_contact
from core.mapper import internal_support_to_hubspot_ticket
from models.InternalTickets import InternalTickets
from models.HubspotContact import HubspotContact
from connections.redis_connection import redis

# HubSpot configuration
HUBSPOT_PIPELINE_ID = "0"   # Replace with your actual pipeline ID
HUBSPOT_STAGE_ID = "1"      # Replace with your actual stage ID


# async def sync_customers():
#     """Sync customers from Project 1 to HubSpot and store contact IDs in Redis"""
#     customers_data = await fetch_customer()
#     customers = customers_data.get("customers", [])

#     for cust in customers:
#         email = cust["email"]

#         # Skip if already in Redis
#         if redis.exists(f"Customer:{email}"):
#             continue

#         # Create contact in HubSpot
#         hubspot_contact = HubspotContact(
#             email=email,
#             firstname=cust.get("name", ""),
#             company=cust.get("company", "")
#         )

#         try:
#             result = await create_contact(hubspot_contact)
#             contact_id = result["id"]

#             # Store in Redis
#             redis.set(f"Customer:{email}", contact_id)
#             print(f"Customer synced: {email} → HubSpot ID {contact_id}")

#         except Exception as e:
#             print(f"Failed to sync customer {email}: {e}")


async def sync_tickets():
    """Sync tickets from Project 1 to HubSpot and associate with contacts"""
    tickets_data = await fetch_tickets()
    customers_data = await fetch_customer()
    customers = {c["id"]: c for c in customers_data.get("customers", [])}

    tickets = tickets_data.get("tickets", [])
    synced = []
    failed = []

    for t in tickets:
        try:
            customer = customers.get(t["customer_id"])
            if not customer:
                raise Exception("Customer not found")

            # Enrich ticket
            enriched_ticket = {
                **t,
                "customer_email": customer["email"],
                "customer_name": customer.get("name"),
                "customer_company": customer.get("company"),
                "hs_pipeline": HUBSPOT_PIPELINE_ID,
                "hs_pipeline_stage": HUBSPOT_STAGE_ID
            }

            # Create internal ticket object
            internal_ticket = InternalTickets(**enriched_ticket)
            print(f"Processing ticket: {internal_ticket.title}")

            # Check Redis cache
            cache_key = f"Tickets:{internal_ticket.id}"
            if redis.exists(cache_key):
                print(f"Already synced: {internal_ticket.id}")
                continue

            # Map to HubSpot ticket
            hubspot_ticket = internal_support_to_hubspot_ticket(internal_ticket)
            hubspot_ticket.hs_pipeline = HUBSPOT_PIPELINE_ID
            hubspot_ticket.hs_pipeline_stage = HUBSPOT_STAGE_ID

            # Create ticket in HubSpot
            try:
                result = await create_tickets(hubspot_ticket)
                ticket_id = result["id"]
                print(f"Created HubSpot ticket: {ticket_id}")
            except Exception as e:
                raise Exception(f"HubSpot ticket creation failed: {e}")

            # Get contact ID from Redis
            contact_id = redis.get(f"Customer:{internal_ticket.customer_email}")
            if not contact_id:
                raise Exception("Customer not synced in HubSpot")

            # Decode if bytes
            if isinstance(contact_id, bytes):
                contact_id = contact_id.decode()

            # Associate ticket with contact
            try:
                await associate_ticket_with_contact(ticket_id, contact_id)
            except Exception as e:
                raise Exception(f"Association failed: {e}")

            # Cache ticket sync
            redis.set(cache_key, ticket_id)
            synced.append(internal_ticket.id)

        except Exception as e:
            print(f"ERROR for ticket '{t.get('title')}': {e}")
            failed.append({"ticket": t, "error": str(e)})

    return {"synced": synced, "failed": failed}


# async def main():
#     print("Syncing customers...")
#     await sync_customers()
#     print("Syncing tickets...")
#     result = await sync_tickets()
#     print("Sync complete")
#     print("Synced tickets:", result["synced"])
#     print("Failed tickets:", result["failed"])


# if __name__ == "__main__":
#     asyncio.run(main())
