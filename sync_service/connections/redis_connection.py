import redis
import json
from flask import jsonify
redis=redis.Redis(
    host="localhost",
    port=6379,
    decode_responses=True
)

def get_cache(key):
    data=redis.get(key)
    return json.loads(data) if data else None

def set_cache(key,value,ttl=100):
    redis.setex(key,ttl,json.dumps(value))

def delete_cache(key):
    redis.delete(key)
    
