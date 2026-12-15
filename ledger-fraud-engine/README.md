# Double-Entry Ledger & Fraud Alert Engine

An append-only double-entry ledger with idempotent transfers and a rule-based fraud alert engine.

## Design decisions
- Integer money: amounts stored as BIGINT paise, never floats.
- Idempotency: UNIQUE key on transactions + ON CONFLICT DO NOTHING.
- Append-only: DB triggers block UPDATE/DELETE on ledger tables.
- Balanced entries: deferred constraint trigger enforces sum(entries) = 0.
- Concurrency safety: row locks (FOR UPDATE) taken in sorted order.

## Roadmap
- [x] Schema + core transfer logic
- [ ] API + tests (incl. concurrency)
- [ ] Fraud rules + alerts table
- [ ] React dashboard
- [ ] Load test results + architecture diagram
