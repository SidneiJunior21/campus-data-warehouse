import os
from contextlib import contextmanager
from pathlib import Path

import psycopg2
from dotenv import load_dotenv
from psycopg2.extras import RealDictCursor
from pymongo import MongoClient

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def get_mongo_client():
    uri = os.getenv("MONGO_URI", "mongodb://localhost:27017")
    return MongoClient(uri, serverSelectionTimeoutMS=10000)


def get_mongo_db(client=None):
    db_name = os.getenv("MONGO_DB", "universidade_nosql")
    if client is None:
        client = get_mongo_client()
    return client[db_name]


@contextmanager
def mongo_session():
    """Gerencia ciclo de vida do cliente MongoDB e entrega o objeto Database."""
    client = get_mongo_client()
    try:
        yield get_mongo_db(client)
    finally:
        client.close()


def get_pg_connection():
    """Conexao com o PostgreSQL da Parte 1 (AWS RDS) para migracao inicial."""
    return psycopg2.connect(
        host=os.getenv("PG_HOST", os.getenv("DB_HOST", "localhost")),
        port=int(os.getenv("PG_PORT", os.getenv("DB_PORT", "5432"))),
        dbname=os.getenv("PG_NAME", os.getenv("DB_NAME", "universidade_db")),
        user=os.getenv("PG_USER", os.getenv("DB_USER", "postgres")),
        password=os.getenv("PG_PASSWORD", os.getenv("DB_PASSWORD", "")),
        sslmode=os.getenv("PG_SSLMODE", os.getenv("DB_SSLMODE", "prefer")),
        connect_timeout=10,
    )


@contextmanager
def get_pg_cursor():
    conn = get_pg_connection()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            yield cur
    finally:
        conn.close()
