import httpx
from connections.redis_connection import redis
from config import PROJECT1_URL

TOKEN_KEY="project1_jwt"

async def login_to_project():
    async with httpx.AsyncClient() as client:
        response=await client.post(
            f"{PROJECT1_URL}/auth/login",
            json={
                "email":"admin@gmail.com",
                "password":"diya123"
            }
        )
    response.raise_for_status()
    token=response.json()["access_token"]

    redis.setex(TOKEN_KEY,3600,token)
    return token

async def get_project_token():
    token=redis.get(TOKEN_KEY)
    print("Err:",token)
    if token:
        return token
    return await login_to_project()
    