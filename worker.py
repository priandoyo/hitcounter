import time
import redis

from database import get_connection, initialize_database

SYNC_INTERVAL = 10

# Connect to Redis
r = redis.Redis(
    host="localhost",
    port=6379,
    decode_responses=True,
    socket_connect_timeout=3,
    socket_timeout=3
)


def sync_counter():

    # Read current counter from Redis
    redis_total = int(r.get("visitor_count") or 0)

    # Update SQLite with the latest snapshot
    with get_connection() as conn:

        conn.execute(
            """
            UPDATE counter
            SET visitors = ?
            WHERE id = 1
            """,
            (redis_total,)
        )

    print(f"SQLite synchronized: {redis_total}")


if __name__ == "__main__":

    # Ensure SQLite database exists
    initialize_database()

    print("Background worker started.")
    print(f"Synchronization interval: {SYNC_INTERVAL} seconds")

    while True:

        try:
            sync_counter()

        except redis.RedisError as exc:
            print(f"Redis connection error: {exc}")

        except Exception as exc:
            print(f"Worker error: {exc}")

        time.sleep(SYNC_INTERVAL)
