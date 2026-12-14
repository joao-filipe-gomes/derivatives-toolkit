"""Interest-rate swaps (IRS) used to change a loan from floating to fixed and back.

The swap rate quoted by the bank has a bid and an ask around the equilibrium rate:
ask = equilibrium + margin (the client buys the swap: pays fixed, receives floating),
bid = equilibrium - margin (the client sells the swap: receives fixed, pays floating).
"""
from __future__ import annotations


def swap_ask(equilibrium: float, margin: float) -> float:
    return equilibrium + margin


def swap_bid(equilibrium: float, margin: float) -> float:
    return equilibrium - margin


def floating_to_fixed(spread: float, equilibrium: float, margin: float) -> float:
    """All-in fixed rate of a loan at floating + spread after buying an IRS.

    Loan: pays floating + spread.  Swap bought: pays the fixed ask rate, receives floating.
    Net: spread + ask.
    """
    return spread + swap_ask(equilibrium, margin)


def fixed_to_floating_spread(fixed_rate: float, equilibrium: float, margin: float) -> float:
    """Spread over the floating rate of a fixed-rate loan after selling an IRS.

    Loan: pays fixed.  Swap sold: receives the fixed bid rate, pays floating.
    Net: floating + (fixed - bid).
    """
    return fixed_rate - swap_bid(equilibrium, margin)
