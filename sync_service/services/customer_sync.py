from services.project1_clients import fetch_customer
from core.mapper import internal_support_to_hubspot_customer
from connections.redis_connection import redis
from models.HubspotContact import HubspotContact
from models.InternalCustomer import InternalCustomer
from services.hubspot_client import create_contact
import re

EMAIL_REGEX = r"^[\w\.-]+@[\w\.-]+\.\w+$"

def is_valid_email(email: str) -> bool:
    return re.match(EMAIL_REGEX, email) is not None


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

            redis_key = f"Customer:{internal_cust.email}"
            if redis.exists(redis_key):
                print("Already synced:", internal_cust.email)
                continue

            # print("Create_contact called for:", internal_cust.email)
            # print("Create_contact called for:", internal_cust.company)

            hubspot_customer = internal_support_to_hubspot_customer(internal_cust)
            result = await create_contact(hubspot_customer)

            redis.set(redis_key, result["id"])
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
