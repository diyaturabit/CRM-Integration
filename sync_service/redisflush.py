from connections.redis_connection import redis


redis.flushdb()
print("✅ Redis cache cleared")
