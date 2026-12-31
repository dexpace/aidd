"""Imports partners' prices."""

from prices.model import Price, State


def total(prices: list[Price]) -> int:
    """Return the sum of the active prices, in cents."""
    return sum(p.cents for p in prices if p.state is State.ACTIVE)
