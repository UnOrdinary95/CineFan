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
