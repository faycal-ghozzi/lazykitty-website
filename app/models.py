"""Place your data models here."""
from dataclasses import dataclass


@dataclass
class User:
    id: int
    name: str
    email: str
