CREATE TABLE alerts (
    id             BIGSERIAL PRIMARY KEY,
    transaction_id BIGINT REFERENCES transactions(id),
    account_id     BIGINT REFERENCES accounts(id),
    rule           TEXT NOT NULL,
    severity       TEXT NOT NULL DEFAULT 'medium',
    details        JSONB,
    created_at     TIMESTAMPTZ NOT NULL DEFAULT now()
);
