import redis

redis_client = redis.Redis(host="localhost", port=6379, db=0, decode_responses=True)

COUNTER_KEY = "site_visits"


def increment_visits() -> int:
    return redis_client.incr(COUNTER_KEY)


def get_visits() -> int:
    value = redis_client.get(COUNTER_KEY)
    return int(value) if value is not None else 0