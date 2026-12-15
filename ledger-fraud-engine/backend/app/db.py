import os
import psycopg

DATABASE_URL = os.getenv(
    "DATABASE_URL", "postgresql://ledger:ledger@localhost:5432/ledger"
)


def get_conn():
    return psycopg.connect(DATABASE_URL)
