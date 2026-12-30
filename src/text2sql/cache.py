import redis
from langchain_core.globals import set_llm_cache
from langchain_redis import RedisCache

from text2sql import config

try:
    client = redis.from_url(config.REDIS_URL, socket_connect_timeout=3)
    client.execute_command("JSON.GET", "check")
    set_llm_cache(RedisCache(redis_client=client, ttl=config.CACHE_SECONDS))
    print("Redis cache is ON")
except (redis.RedisError, ValueError) as error:
    print("Redis cache is OFF:", error)