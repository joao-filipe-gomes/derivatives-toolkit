"""Put option versus forward, for a client who wants to lock in a price (hedging)."""
from __future__ import annotations

import math


def put_payoff(strike: float, spot: float) -> float:
    return max(strike - spot, 0.0)


def put_net_result(strike: float, premium: float, spot: float) -> float:
    """Result of the hedge with a put, after paying the premium (per unit)."""
    return put_payoff(strike, spot) - premium


def forward_result(forward_price: float, spot: float) -> float:
    """Result of a forward locked at ``forward_price`` against the spot at maturity (per unit)."""
    return forward_price - spot


def breakeven_spot(strike: float, premium: float, forward_price: float):
    """Spot above which the put hedge beats the forward, or None if it never does / always does.

    For spot >= strike the put is not exercised and costs the premium: -premium > forward - spot
    exactly when spot > forward + premium. For spot < strike the put gives strike - spot - premium,
    which beats the forward everywhere or nowhere depending on strike - premium vs the forward price.
    """
    if strike - premium > forward_price:
        return None          # the put is better at every spot
    s = forward_price + premium
    return s if s >= strike else None


def compare(strike: float, premium: float, forward_price: float, spots: list[float]) -> list[dict]:
    rows = []
    for s in spots:
        put, fwd = put_net_result(strike, premium, s), forward_result(forward_price, s)
        rows.append({
            "spot": s,
            "put_exercised": s < strike,
            "put_result": put,
            "forward_result": fwd,
            "better": "indifferent" if math.isclose(put, fwd, abs_tol=1e-12) else ("put" if put > fwd else "forward"),
        })
    return rows
