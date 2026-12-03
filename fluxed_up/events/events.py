__all__ = ["Event"]

from enum import Enum, auto


class Event(Enum):
    READY = auto()
    MESSAGE = auto()
    EDIT = auto()
    GUILD_AVAILABLE = auto()
