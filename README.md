# Redis Hit Counter

A simple demonstration of Python, Flask, Redis, and SQLite working together.

## Architecture

- Flask: receives HTTP requests.
- Redis: stores the live visitor counter in memory.
- Worker: synchronizes Redis into SQLite every 10 seconds.
- SQLite: stores the persistent visitor count.

```text
Browser
   |
   v
Flask (app.py)
   |
   | INCR visitor_count
   v
Redis
   |
   | Read counter every 10 seconds
   v
Worker (worker.py)
   |
   | SQL UPDATE
   v
SQLite (visitor.db)
```

## Requirements

- Python 3
- Redis server
- pip

## Installation

Install Redis:

```bash
sudo apt-get update
sudo apt-get install -y redis-server sqlite3
sudo service redis-server start
```

Check Redis:

```bash
redis-cli ping
```

Install Python dependencies:

```bash
pip install -r requirements.txt
```

Initialize SQLite:

```bash
python database.py
```

## Run the application

Terminal 1 — Background worker:

```bash
python worker.py
```

Terminal 2 — Flask application:

```bash
python app.py
```

Open Google Cloud Shell Web Preview on port 5000.

## Test

Visit:

- `/` — Increment visitor counter.
- `/count` — Read current Redis counter.
- `/health` — Check Redis connectivity.

Inspect Redis:

```bash
redis-cli GET visitor_count
```

Inspect SQLite:

```bash
sqlite3 visitor.db "SELECT * FROM counter;"
```

## How it works

1. Browser sends a request to Flask.
2. Flask increments Redis.
3. Redis immediately returns the updated counter.
4. Background worker reads Redis periodically.
5. Worker persists the additional visits into SQLite.

Redis is used for fast in-memory operations.
SQLite is used for persistent storage.

## Note

This is an educational demonstration. Periodic synchronization can lose recent visits if Redis data is lost before persistence. A production system needs appropriate Redis persistence and a more robust event-delivery mechanism.
