from __future__ import annotations

from dataclasses import dataclass

@dataclass(slots=True)
class User:
    id: int
    pen_name: str
    dm_user: bool


@dataclass(slots=True)
class Mail:
    id: int
    body: str
    sender_id: int
    recipient_id: int | None