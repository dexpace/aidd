"""Imports partners' prices."""

import logging
from datetime import datetime, timedelta
from urllib.parse import urlsplit

from prices.model import Database, Price, Server, Settings, State

LONGEST = timedelta(days=366)

log = logging.getLogger("prices")


def total(prices: list[Price]) -> int:
    """Return the sum of the active prices, in cents."""
    return sum(p.cents for p in prices if p.state is State.ACTIVE)


def import_prices(settings: Settings, server: Server, database: Database) -> None:
    """Insert every price of the partner's file, or none and raise what went wrong."""
    where = f"{settings.partner} from {urlsplit(settings.url).hostname}"
    try:
        count = _import(settings, server, database)
    except Exception as e:
        log.error("import of %s failed: %s", where, type(e).__name__)
        raise
    log.info("import of %s: %d prices", where, count)


def _import(settings: Settings, server: Server, database: Database) -> int:
    count = 0
    with server.open(settings.url) as file:
        transaction = database.begin()
        try:
            for line in file:
                transaction.insert(_price(line))
                count += 1
            transaction.commit()
        except Exception as first:
            try:
                transaction.rollback()
            except Exception as second:
                first.add_note(f"the rollback failed too: {second!r}")
            raise
    return count


def _price(line: str) -> Price:
    sku, cents, state = line.strip().split(",")
    return Price(sku, int(cents), _state(state))


def _state(text: str) -> State:
    try:
        return State(text)
    except ValueError:
        return State.OTHER


def next_import(settings: Settings, last: datetime) -> datetime:
    """Return when the next import is due, a year away at most. An interval that is not above nought
    is refused by a ValueError."""
    if settings.every_seconds <= 0:
        raise ValueError(f"{settings.partner}: every_seconds is {settings.every_seconds}")
    return last + timedelta(seconds=min(settings.every_seconds, LONGEST.total_seconds()))
