from flask import Flask
import redis

app = Flask(__name__)

# Connect to Redis
r = redis.Redis(
    host="localhost",
    port=6379,
    decode_responses=True
)


@app.route("/")
def home():
    # Increment Redis counter
    count = r.incr("visitor_count")

    return f"""
    <!doctype html>
    <html>
      <head><title>Redis Hit Counter</title></head>
      <body>
        <h1>Welcome!</h1>
        <h2>Total visits: {count}</h2>
        <p>Refresh to increment the counter.</p>
        <p><a href="/count">View JSON counter</a></p>
      </body>
    </html>
    """


@app.route("/count")
def get_count():
    count = int(r.get("visitor_count") or 0)
    return {"visitors_in_redis": count}


@app.route("/health")
def health():
    r.ping()
    return {"status": "ok", "redis": "connected"}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
