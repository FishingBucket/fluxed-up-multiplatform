__all__ = ["Event"]

from enum import Enum, auto


class Event(Enum):
    CONNECT = auto()
    READY = auto()
    MESSAGE = auto()
    EDIT = auto()
    GUILD_AVAILABLE = auto()
