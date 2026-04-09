import redis

cache = redis.Redis(host="localhost", port=6379, db=0)


def get_cache(key):

    data = cache.get(key)

    if data:
        return data.decode()

    return None


def set_cache(key, value, exp=60):

    cache.setex(key, exp, value)