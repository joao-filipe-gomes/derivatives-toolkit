"""Currency forwards priced from interest-rate parity, with the bank's commercial margin.

Quote convention: a rate such as EUR/CHF = 1.40 means 1 EUR = 1.40 CHF. The "base" currency is
EUR and the "quote" currency is CHF. Interest is simple, months / 12 of the annual rate.
"""
from __future__ import annotations


def forward_equilibrium(spot: float, r_quote: float, r_base: float, months: float = 12.0) -> float:
    """Equilibrium (no-arbitrage) forward: spot * (1 + r_quote * m/12) / (1 + r_base * m/12)."""
    t = months / 12
    return spot * (1 + r_quote * t) / (1 + r_base * t)


def counter_price(equilibrium: float, margin: float, client_sells_base: bool) -> float:
    """Price the bank gives the client over the counter.

    The bank buys the base currency from a client who sells it forward: equilibrium - margin.
    The bank sells the base currency to a client who buys it forward: equilibrium + margin.
    """
    return equilibrium - margin if client_sells_base else equilibrium + margin


def hedged_foreign_loan(home_amount: float, spot: float, loan_rate: float, r_quote: float, r_base: float,
                        margin: float, months: float = 12.0, home_loan_rate: float | None = None,
                        forward_spot: float | None = None) -> dict:
    """Borrow in the quote currency, convert at spot, and fix the repayment with a forward.

    The client receives ``home_amount`` (base currency) by selling the borrowed quote currency at
    spot, repays principal + interest in quote currency, and buys that amount forward by selling
    base currency at the over-the-counter forward price.

    ``spot`` is the rate used to convert the loan; ``forward_spot`` (default: the same) is the spot
    from which the forward is priced, for when the bank quotes different bid and ask spots.
    """
    quote_nominal = home_amount * spot
    quote_repayment = quote_nominal * (1 + loan_rate * months / 12)
    eq = forward_equilibrium(spot if forward_spot is None else forward_spot, r_quote, r_base, months)
    fwd = counter_price(eq, margin, client_sells_base=True)
    home_cost = quote_repayment / fwd
    out = {
        "quote_nominal": quote_nominal,
        "quote_repayment": quote_repayment,
        "forward_equilibrium": eq,
        "forward_counter": fwd,
        "home_cost": home_cost,
    }
    if home_loan_rate is not None:
        direct = home_amount * (1 + home_loan_rate * months / 12)
        out["home_cost_direct_loan"] = direct
        out["saving_vs_direct_loan"] = direct - home_cost
    return out


def roll_forward(foreign_amount: float, original_rate: float, cancel_rate: float, new_rate: float) -> dict:
    """Extend a forward in which the client BUYS ``foreign_amount`` of the quote currency.

    1. Original forward: pays foreign_amount / original_rate in base currency.
    2. Cancel it by selling the same amount at ``cancel_rate``: receives foreign_amount / cancel_rate.
    3. New (longer) forward bought at ``new_rate``: pays foreign_amount / new_rate.

    Returns the net base-currency cost and the effective rate, positive numbers meaning cost.
    """
    original_cost = foreign_amount / original_rate
    cancel_proceeds = foreign_amount / cancel_rate
    new_cost = foreign_amount / new_rate
    net_cost = original_cost - cancel_proceeds + new_cost
    return {
        "original_cost": original_cost,
        "cancel_proceeds": cancel_proceeds,
        "cost_of_cancelling": original_cost - cancel_proceeds,
        "new_forward_cost": new_cost,
        "net_cost": net_cost,
        "effective_rate": foreign_amount / net_cost,
    }
