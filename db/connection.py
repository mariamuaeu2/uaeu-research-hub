import os
from contextlib import contextmanager
from urllib.parse import urlparse

import psycopg
from psycopg.rows import dict_row


def get_database_url() -> str:
    database_url = os.getenv('DATABASE_URL')
    if database_url:
        return database_url

    host = os.getenv('PGHOST', 'localhost')
    port = os.getenv('PGPORT', '5432')
    dbname = os.getenv('PGDATABASE', 'uaeu_research_hub')
    user = os.getenv('PGUSER', 'postgres')
    password = os.getenv('PGPASSWORD', 'postgres')
    return f'postgresql://{user}:{password}@{host}:{port}/{dbname}'


DATABASE_URL = get_database_url()


class PGConnectionWrapper:
    def __init__(self, conn: psycopg.Connection):
        self._conn = conn

    @staticmethod
    def _translate(query: str) -> str:
        return query.replace('?', '%s')

    def cursor(self):
        return self._conn.cursor(row_factory=dict_row)

    def execute(self, query: str, params=None):
        cur = self.cursor()
        cur.execute(self._translate(query), params or ())
        return cur

    def executescript(self, script: str):
        statements = [stmt.strip() for stmt in script.split(';') if stmt.strip()]
        with self.cursor() as cur:
            for stmt in statements:
                cur.execute(stmt)

    def commit(self):
        self._conn.commit()

    def rollback(self):
        self._conn.rollback()

    def close(self):
        self._conn.close()



def admin_connection():
    parsed = urlparse(DATABASE_URL)
    dbname = (parsed.path or '').lstrip('/') or os.getenv('PGDATABASE', 'postgres')
    admin_db = os.getenv('PGADMIN_DATABASE', 'postgres')
    target_db = admin_db if dbname != admin_db else dbname
    path = f'/{target_db}'
    admin_url = parsed._replace(path=path).geturl()
    return psycopg.connect(admin_url, autocommit=True, row_factory=dict_row)


def ensure_database_exists():
    parsed = urlparse(DATABASE_URL)
    dbname = (parsed.path or '').lstrip('/')
    if not dbname:
        return
    try:
        with admin_connection() as conn:
            exists = conn.execute('SELECT 1 FROM pg_database WHERE datname = %s', (dbname,)).fetchone()
            if not exists:
                conn.execute(f'CREATE DATABASE "{dbname}"')
    except Exception:
        # If the connected user cannot create databases, assume it already exists
        pass


def get_connection():
    ensure_database_exists()
    conn = psycopg.connect(DATABASE_URL, row_factory=dict_row)
    return PGConnectionWrapper(conn)
