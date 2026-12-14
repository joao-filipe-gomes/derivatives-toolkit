"""Futures margin account with daily settlement (mark to market)."""
from __future__ import annotations


def margin_account(prices: list[float], initial_margin: float, contract_size: float,
                   position: str = "long", contracts: float = 1, maintenance: float | None = None) -> list[dict]:
    """Daily margin balance of a futures position.

    ``prices[0]`` is the entry price; each later price settles the day's gain or loss into the
    account: (price - previous price) * contract_size * contracts for a long position, the opposite
    for a short one. If ``maintenance`` is given and the balance falls below it, a margin call tops
    the balance back up to the initial margin (the usual exchange mechanism).
    """
    if position not in ("long", "short"):
        raise ValueError("position must be 'long' or 'short'")
    sign = 1 if position == "long" else -1
    balance = initial_margin
    rows = [{"price": prices[0], "pnl": 0.0, "margin_call": 0.0, "balance": balance}]
    for prev, price in zip(prices, prices[1:]):
        pnl = sign * (price - prev) * contract_size * contracts
        balance += pnl
        call = 0.0
        if maintenance is not None and balance < maintenance:
            call = initial_margin - balance
            balance = initial_margin
        rows.append({"price": price, "pnl": pnl, "margin_call": call, "balance": balance})
    return rows
