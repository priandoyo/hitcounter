# Redis Hit Counter

A hands-on workshop demonstrating how a Python web application can use **Redis for fast, real-time counter updates** and **SQLite for periodic persistence**.

The project is intentionally small: Flask handles HTTP requests, Redis keeps the live visitor count in memory, and a separate Python worker periodically copies that count into a SQLite database.

Repository: https://github.com/priandoyo/hitcounter

---

## 1. What You Will Build

A visitor hit counter with three independent components:

| Component | File | Responsibility |
|---|---|---|
| Web application | `app.py` | Receives browser requests and increments Redis |
| Background worker | `worker.py` | Reads Redis periodically and synchronizes SQLite |
| Database setup | `database.py` | Creates and initializes SQLite |

Supporting files:

- `requirements.txt` — Python dependencies.
- `.gitignore` — excludes local runtime files, including the SQLite database.

The file `visitor.db` is generated locally when the database is initialized. It is not source code and should not be committed to Git.

## 2. Architecture

```text
                      HTTP request
Browser ---------------------------------> Flask application
                                              app.py
                                                |
                                                | INCR visitor_count
                                                v
                                          Redis server
                                          Live counter
                                                |
                                                | Read current total
                                                | every 10 seconds
                                                v
                                         Background worker
                                            worker.py
                                                |
                                                | SQL UPDATE
                                                v
                                         SQLite database
                                            visitor.db
                                         Persisted counter
```

### Component Responsibilities

**Flask / Python application**

Flask exposes HTTP endpoints. When a visitor opens the homepage, Python sends the Redis command `INCR visitor_count`. Redis increments the value and returns the new count. Flask puts that value into the HTML response.

**Redis**

Redis is an in-memory data store. In this project, it holds the live counter under the key `visitor_count`. The Redis command `INCR` increments an integer atomically, so concurrent requests do not overwrite one another's increments.

**Background worker**

The worker is a separate Python process. Every 10 seconds it reads the current Redis counter and writes a snapshot of that value to SQLite. It does not handle browser requests.

**SQLite**

SQLite is a relational database engine that stores data in a local file, `visitor.db`. The worker uses SQL to update the counter row. No separate SQLite server is required.

## 3. Key Concepts Demonstrated

### In-memory Data vs Persistent Storage

Redis keeps the live counter in memory for quick access. SQLite stores data in a database file. They serve different roles; Redis does not replace SQLite in this example.

### SQL Inside Python

The project uses Python's built-in `sqlite3` module to communicate with SQLite. SQL statements are strings passed to the database engine.

For example:

```sql
UPDATE counter
SET visitors = ?
WHERE id = 1;
```

The question mark is a parameter placeholder. Python supplies the value separately rather than inserting it into the SQL string.

### Atomic Increment

The Flask application runs:

```redis
INCR visitor_count
```

This is a Redis command, not SQL. Redis performs the increment as one atomic operation.

### Background Processing and Eventual Consistency

The web request does not wait for SQLite to be updated. Flask updates Redis and returns a response. The background worker updates SQLite later, on its own schedule.

For a period, Redis and SQLite can therefore show different values.

Once the worker completes a synchronization cycle, SQLite should reflect the Redis snapshot it read.

This is an example of **eventual consistency**: the two stores are temporarily out of sync but are expected to converge when updates stop and synchronization succeeds.

### Separation of Responsibilities

The Flask application does not need to know how SQLite is structured. It writes to Redis. The background worker is responsible for persistence.

This makes the roles of the web process and the background process easy to understand.

## 4. Project Structure

```text
hitcounter/
├── app.py
├── worker.py
├── database.py
├── requirements.txt
├── README.md
├── .gitignore
└── visitor.db          # Generated locally; not committed
```

## 5. Run the Workshop in Google Cloud Shell

Google Cloud Shell provides a Linux environment with a browser-based terminal, making it convenient to run Redis, Flask, and the worker as separate processes.

### Step 1 — Open Cloud Shell

Open Google Cloud Console and start Cloud Shell.

### Step 2 — Clone the Repository

```bash
git clone https://github.com/priandoyo/hitcounter.git

cd hitcounter
```

### Step 3 — Install Redis and SQLite CLI

```bash
sudo apt-get update

sudo apt-get install -y redis-server sqlite3
```

### Step 4 — Start Redis

```bash
sudo service redis-server start
```

Check that Redis is responding:

```bash
redis-cli ping
```

Expected response:

```text
PONG
```

Redis normally listens on port `6379`.

### Step 5 — Install Python Dependencies

```bash
pip install -r requirements.txt
```

The dependencies are Flask and the Python Redis client.

SQLite support is included with Python through the standard-library `sqlite3` module.

### Step 6 — Initialize SQLite

```bash
python database.py
```

Expected output:

```text
SQLite database ready: visitor.db
```

This creates the file `visitor.db` and a table named `counter`, with one initial row:

| id | visitors |
|---:|---:|
| 1 | 0 |

The database file is generated in the project directory.

### Step 7 — Start the Background Worker (Terminal 1)

Open a second Cloud Shell terminal, enter the project directory, and run:

```bash
cd ~/hitcounter

python worker.py
```

Expected output will look like:

```text
Background worker started.
Synchronization interval: 10 seconds
SQLite synchronized: 0
SQLite synchronized: 0
```

Keep this terminal running.

The worker continues to synchronize Redis to SQLite every 10 seconds.

### Step 8 — Start Flask (Terminal 2)

Open another Cloud Shell terminal and run:

```bash
cd ~/hitcounter

python app.py
```

Flask listens on port `5000` and binds to `0.0.0.0`, allowing Cloud Shell Web Preview to reach it.

### Step 9 — Open the Web Application

In Cloud Shell, select:

**Web Preview → Preview on port 5000**

The homepage is:

```text
/
```

Every refresh of the homepage increments the Redis counter.

Other endpoints:

| Endpoint | Behaviour |
|---|---|
| `/` | Increments the Redis counter and displays the new value |
| `/count` | Reads the current Redis counter as JSON; does not increment it |
| `/health` | Checks the Flask-to-Redis connection |

Example JSON from `/count`:

```json
{
  "visitors_in_redis": 25
}
```

## 6. Observe Redis and SQLite

Use a third Cloud Shell terminal. Keep Flask and the worker running in their own terminals.

### Read the Live Redis Counter

```bash
redis-cli GET visitor_count
```

Example:

```text
"34"
```

### Read the Persisted SQLite Counter

```bash
sqlite3 visitor.db "SELECT * FROM counter;"
```

Example:

```text
1|34
```

The first column is the row ID; the second is the persisted visitor count.

### Observe the Synchronization Delay

Run this loop to display both values every second:

```bash
while true; do
    echo "----- $(date +%T) -----"

    echo -n "Redis:  "
    redis-cli GET visitor_count

    echo -n "SQLite: "
    sqlite3 visitor.db "SELECT visitors FROM counter;"

    sleep 1
done
```

Now refresh the website several times.

You may see output similar to:

```text
----- 12:20:04 -----
Redis:  "71"
SQLite: 71

----- 12:20:05 -----
Redis:  "73"
SQLite: 71

----- 12:20:06 -----
Redis:  "78"
SQLite: 75

----- 12:20:07 -----
Redis:  "81"
SQLite: 75

----- 12:20:08 -----
Redis:  "85"
SQLite: 75
```

Redis changes as visits arrive. SQLite remains unchanged until the worker performs its next synchronization.

The values should converge after a successful synchronization when traffic has paused.

To make the delay easier to observe during a workshop, change this setting in `worker.py`:

```python
SYNC_INTERVAL = 30
```

Restart the worker after changing the value. SQLite will now be updated every 30 seconds.

## 7. Screenshots

Add your workshop screenshots to a folder named `images/` in this repository.

### Screenshot 1 — Flask Hit Counter

Show the browser displaying the visitor count.

![Flask hit counter](images/01-flask-hitcounter.png)

### Screenshot 2 — Redis Live Counter

Show the result of `redis-cli GET visitor_count`.

![Redis live counter](images/02-redis-counter.png)

### Screenshot 3 — SQLite Persisted Counter

Show the result of `sqlite3 visitor.db "SELECT * FROM counter;"`.

![SQLite persisted counter](images/03-sqlite-counter.png)

### Screenshot 4 — Worker Synchronization

Show the worker terminal printing its periodic synchronization messages.

![Background worker synchronization](images/04-worker-sync.png)

### Screenshot 5 — Eventual Consistency in Action

Show Redis and SQLite side by side while their values temporarily differ and then converge.

![Redis and SQLite synchronization](images/05-eventual-consistency.png)

## 8. Important Design Limitations

This is an educational demonstration of periodic counter snapshots, not a production-grade event-processing pipeline.

- **Redis is the live source in this example.** SQLite receives the latest value read by the worker.
- **Periodic synchronization is not immediate.** SQLite can temporarily lag behind Redis by up to approximately one synchronization interval, plus worker execution time.
- **A snapshot is not an event log.** SQLite stores the total counter, not an individual record for each visitor.
- **Redis data loss matters.** If Redis loses its counter before it is synchronized, recent increments can be lost. Configure Redis persistence appropriately when durability matters.
- **One worker is assumed.** This simple snapshot worker is intended to run as a single process. Multiple independent workers require coordination.
- **The counter is not a unique-visitor metric.** Every homepage request increments the count, including repeated refreshes by the same person.
- **This is not a financial transaction pattern.** A periodically copied counter is suitable for this teaching example, not for authoritative account balances or transaction records.

## 9. Summary

This small application demonstrates how separate components cooperate:

| Technology | Role |
|---|---|
| Python | Application and worker programming language |
| Flask | HTTP application framework |
| Redis | In-memory counter and atomic increment |
| SQLite | Persistent relational database |
| SQL | Language used to update and query SQLite |
| Linux / Cloud Shell | Environment hosting the processes |

The central idea is that **the application can respond quickly using Redis while a separate background process handles persistence to SQLite**.

A small project, but a practical introduction to in-memory data stores, background workers, asynchronous processing, and eventual consistency.
