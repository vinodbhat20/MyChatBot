import os
import psycopg2
from psycopg2.extras import RealDictCursor
from config import DB_CONFIG


def get_connection():
    """Return a new PostgreSQL database connection."""
    return psycopg2.connect(**DB_CONFIG, cursor_factory=RealDictCursor)


def execute_query(query: str, params: tuple = None, fetch: bool = True):
    """
    Run a query and optionally return results as list of dicts.
    For INSERT/UPDATE/DELETE, set fetch=False.
    """
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(query, params)
            if fetch:
                results = cur.fetchall()
            else:
                results = None
            conn.commit()
            return results
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def init_db():
    """Create tables and seed sample data."""
    schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
    seed_path = os.path.join(os.path.dirname(__file__), "seed.sql")

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            with open(schema_path, "r") as f:
                cur.execute(f.read())
            with open(seed_path, "r") as f:
                cur.execute(f.read())
            conn.commit()
            print("✅ Database initialized successfully with sample data.")
    except Exception as e:
        conn.rollback()
        print(f"❌ Error initializing database: {e}")
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    init_db()
