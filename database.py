import sqlite3

DB_FILE = "visitor.db"


def get_connection():
    return sqlite3.connect(DB_FILE, timeout=30)


def initialize_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS counter (
                id INTEGER PRIMARY KEY,
                visitors INTEGER NOT NULL DEFAULT 0
            )
        """)

        conn.execute("""
            INSERT OR IGNORE INTO counter (id, visitors)
            VALUES (1, 0)
        """)


if __name__ == "__main__":
    initialize_database()
    print(f"SQLite database ready: {DB_FILE}")
