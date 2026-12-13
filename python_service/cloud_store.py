"""
Optional persistent PostgreSQL sync for Render cloud hosting.
When DATABASE_URL is set, USER_FEEDBACK and SEARCH_LOG survive Render restarts.
When unset (local dev), falls back cleanly to SQLite with zero overhead.
"""
import os, sqlite3

DATABASE_URL = (os.environ.get("DATABASE_URL") or "").strip()

def _pg_conn():
    if not DATABASE_URL:
        return None
    try:
        import psycopg2
        url = DATABASE_URL.replace("postgres://", "postgresql://", 1)
        return psycopg2.connect(url, connect_timeout=5)
    except Exception:
        return None

def is_cloud_db_active() -> bool:
    return bool(DATABASE_URL)

def init_and_hydrate(sqlite_path: str):
    """Create Postgres tables if needed and restore saved rows into local SQLite on startup."""
    pg = _pg_conn()
    if not pg:
        return False
    try:
        with pg.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS user_feedback (
                    id SERIAL PRIMARY KEY,
                    user_name TEXT DEFAULT 'Anonymous',
                    rating INTEGER DEFAULT 5,
                    category TEXT DEFAULT 'General',
                    object_name TEXT DEFAULT '',
                    message TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS search_log (
                    id SERIAL PRIMARY KEY,
                    search_text TEXT NOT NULL,
                    object_id INTEGER,
                    matched_name TEXT,
                    search_date TEXT NOT NULL
                )
            """)
            pg.commit()

            cur.execute("SELECT user_name, rating, category, object_name, message, created_at FROM user_feedback ORDER BY id ASC LIMIT 500")
            fb_rows = cur.fetchall()
            cur.execute("SELECT search_text, object_id, matched_name, search_date FROM search_log ORDER BY id ASC LIMIT 500")
            sl_rows = cur.fetchall()

        sq = sqlite3.connect(sqlite_path)
        for row in fb_rows:
            exists = sq.execute(
                "SELECT 1 FROM USER_FEEDBACK WHERE user_name=? AND message=? AND created_at=? LIMIT 1",
                (row[0], row[4], row[5])
            ).fetchone()
            if not exists:
                sq.execute(
                    "INSERT INTO USER_FEEDBACK (user_name, rating, category, object_name, message, created_at) VALUES (?,?,?,?,?,?)",
                    row
                )
        for row in sl_rows:
            exists = sq.execute(
                "SELECT 1 FROM SEARCH_LOG WHERE search_text=? AND search_date=? LIMIT 1",
                (row[0], row[3])
            ).fetchone()
            if not exists:
                sq.execute(
                    "INSERT INTO SEARCH_LOG (search_text, object_id, matched_name, search_date) VALUES (?,?,?,?)",
                    row
                )
        sq.commit()
        sq.close()
        return True
    except Exception:
        return False
    finally:
        try:
            pg.close()
        except Exception:
            pass

def mirror_latest_feedback(sqlite_path: str):
    pg = _pg_conn()
    if not pg:
        return
    try:
        sq = sqlite3.connect(sqlite_path)
        row = sq.execute(
            "SELECT user_name, rating, category, object_name, message, created_at FROM USER_FEEDBACK ORDER BY feedback_id DESC LIMIT 1"
        ).fetchone()
        sq.close()
        if row:
            with pg.cursor() as cur:
                cur.execute(
                    "INSERT INTO user_feedback (user_name, rating, category, object_name, message, created_at) VALUES (%s,%s,%s,%s,%s,%s)",
                    row
                )
            pg.commit()
    except Exception:
        pass
    finally:
        try:
            pg.close()
        except Exception:
            pass

def mirror_latest_search(sqlite_path: str):
    pg = _pg_conn()
    if not pg:
        return
    try:
        sq = sqlite3.connect(sqlite_path)
        row = sq.execute(
            "SELECT search_text, object_id, matched_name, search_date FROM SEARCH_LOG ORDER BY search_id DESC LIMIT 1"
        ).fetchone()
        sq.close()
        if row:
            with pg.cursor() as cur:
                cur.execute(
                    "INSERT INTO search_log (search_text, object_id, matched_name, search_date) VALUES (%s,%s,%s,%s)",
                    row
                )
            pg.commit()
    except Exception:
        pass
    finally:
        try:
            pg.close()
        except Exception:
            pass
