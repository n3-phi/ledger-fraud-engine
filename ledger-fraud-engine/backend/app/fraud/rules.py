"""Fraud rules (implement in Week 3).

Planned rules:
  - velocity:       too many transfers from one account in M minutes
  - large_amount:   amount far above the account's average
  - duplicate_like: same sender/receiver/amount within 60s, different keys
  - round_trip:     A->B then B->A quickly
  - new_account:    big transfer soon after account creation
"""


def velocity(conn, tx):
    raise NotImplementedError
