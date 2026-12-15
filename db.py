import psycopg2
import psycopg2.extras


def connect():
    return psycopg2.connect(
        host="localhost",
        port=5433,
        dbname="cinefan",
        user="cinefan",
        password="cinefan",
        cursor_factory=psycopg2.extras.NamedTupleCursor,
    )


def query(sql, params=()):
    conn = connect()
    try:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(sql, params)
            return cur.fetchall()
    finally:
        conn.close()

def execute(sql, params=()):
    conn = connect()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
    finally:
        conn.close()