"""What an import works with."""

import enum
from dataclasses import dataclass
from typing import IO, Protocol


class State(enum.Enum):
    ACTIVE = "active"
    PAUSED = "paused"
    OTHER = "other"  # one we have no name for


@dataclass(frozen=True)
class Price:
    sku: str
    cents: int
    state: State


@dataclass(frozen=True)
class Settings:
    """A partner's settings, as they typed them in."""

    partner: str
    url: str  # of their file, such as sftp://user:password@files.example.com/prices.csv
    every_seconds: int  # between two imports


class Server(Protocol):
    def open(self, url: str) -> IO[str]: ...


class Transaction(Protocol):
    def insert(self, price: Price) -> None: ...

    def commit(self) -> None: ...

    def rollback(self) -> None: ...


class Database(Protocol):
    def begin(self) -> Transaction: ...
