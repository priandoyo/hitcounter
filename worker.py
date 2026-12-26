import time
import redis

from database import get_connection, initialize_database

SYNC_INTERVAL = 10

r = redis.Redis(
    host="localhost",
    port=6379,
    decode_responses=True
)


def sync_counter():

    # Read Redis counter
    redis_total = int(r.get("visitor_count") or 0)

    with get_connection() as conn:

        # Read SQLite counter
        row = conn.execute(
            "SELECT visitors FROM counter WHERE id = 1"
        ).fetchone()

        sqlite_total = row[0] if row else 0

        # Calculate unsaved visits
        difference = redis_total - sqlite_total

        if difference > 0:
            conn.execute(
                """
                UPDATE counter
                SET visitors = visitors + ?
                WHERE id = 1
                """,
                (difference,)
            )

        saved_total = conn.execute(
            "SELECT visitors FROM counter WHERE id = 1"
        ).fetchone()[0]

    print(
        f"Redis: {redis_total} | "
        f"SQLite: {saved_total} | "
        f"New visits persisted: {max(difference, 0)}"
    )


if __name__ == "__main__":

    initialize_database()

    print("Background worker started.")

    while True:
        try:
            sync_counter()
        except redis.RedisError as exc:
            print(f"Redis error: {exc}")
        except Exception as exc:
            print(f"Worker error: {exc}")

        time.sleep(SYNC_INTERVAL)
