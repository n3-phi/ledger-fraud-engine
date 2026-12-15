from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from .db import get_conn
from .ledger import transfer, get_balance

app = FastAPI(title="Ledger & Fraud Alert Engine")


class AccountIn(BaseModel):
    name: str
    allow_negative: bool = False


class TransferIn(BaseModel):
    idempotency_key: str
    from_account: int
    to_account: int
    amount: int  # paise
    description: str = ""


@app.post("/accounts")
def create_account(body: AccountIn):
    with get_conn() as conn:
        row = conn.execute(
            "INSERT INTO accounts (name, allow_negative) VALUES (%s, %s) RETURNING id",
            (body.name, body.allow_negative),
        ).fetchone()
    return {"id": row[0]}


@app.post("/transfers")
def create_transfer(body: TransferIn):
    try:
        with get_conn() as conn:
            return transfer(
                conn, body.idempotency_key, body.from_account,
                body.to_account, body.amount, body.description,
            )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/accounts/{account_id}/balance")
def balance(account_id: int):
    with get_conn() as conn:
        return {"account_id": account_id, "balance_paise": get_balance(conn, account_id)}
