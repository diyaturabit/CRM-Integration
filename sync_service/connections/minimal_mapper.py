import redis.asyncio as redis



redis = redis.from_url("redis://localhost", decode_responses=True)


async def get_customer_hubspot_id(internal_id: int):
    return await redis.get(f"customer:{internal_id}")

async def set_customer_mapping(internal_id: int, hubspot_id: str):
    await redis.set(f"customer:{internal_id}", hubspot_id)


async def get_ticket_hubspot_id(internal_id: int):
    return await redis.get(f"ticket:{internal_id}")

async def set_ticket_mapping(internal_id: int, hubspot_id: str):
    await redis.set(f"ticket:{internal_id}", hubspot_id)
