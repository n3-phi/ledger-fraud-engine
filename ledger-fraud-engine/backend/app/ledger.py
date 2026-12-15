import hashlib
import json


def transfer(conn, key: str, from_id: int, to_id: int, amount: int, desc: str = ""):
    """Move `amount` paise from one account to another, safely and idempotently."""
    if amount <= 0:
        raise ValueError("amount must be positive (in paise)")
    if from_id == to_id:
        raise ValueError("cannot transfer to the same account")

    req_hash = hashlib.sha256(
        json.dumps([from_id, to_id, amount], sort_keys=True).encode()
    ).hexdigest()

    with conn.transaction():
        # 1. Idempotency: try to claim the key
        row = conn.execute(
            """INSERT INTO transactions (idempotency_key, request_hash, description)
               VALUES (%s, %s, %s)
               ON CONFLICT (idempotency_key) DO NOTHING
               RETURNING id""",
            (key, req_hash, desc),
        ).fetchone()

        if row is None:
            existing = conn.execute(
                "SELECT id, request_hash FROM transactions WHERE idempotency_key = %s",
                (key,),
            ).fetchone()
            if existing[1] != req_hash:
                raise ValueError("idempotency key reused with different request")
            return {"transaction_id": existing[0], "duplicate": True}

        tx_id = row[0]

        # 2. Lock both accounts in a fixed order (prevents deadlocks)
        accounts = conn.execute(
            "SELECT id, allow_negative FROM accounts WHERE id = ANY(%s) ORDER BY id FOR UPDATE",
            ([from_id, to_id],),
        ).fetchall()
        if len(accounts) != 2:
            raise ValueError("account not found")

        # 3. Check balance while holding the lock
        sender = next(a for a in accounts if a[0] == from_id)
        balance = conn.execute(
            "SELECT COALESCE(SUM(amount), 0) FROM entries WHERE account_id = %s",
            (from_id,),
        ).fetchone()[0]
        if balance < amount and not sender[1]:
            raise ValueError("insufficient funds")

        # 4. Two balanced entries
        conn.execute(
            "INSERT INTO entries (transaction_id, account_id, amount) VALUES (%s,%s,%s),(%s,%s,%s)",
            (tx_id, from_id, -amount, tx_id, to_id, amount),
        )
    return {"transaction_id": tx_id, "duplicate": False}


def get_balance(conn, account_id: int) -> int:
    return conn.execute(
        "SELECT COALESCE(SUM(amount), 0) FROM entries WHERE account_id = %s",
        (account_id,),
    ).fetchone()[0]
