__all__ = ["ClientConfig"]

from typing import Self

from ..events import EventRegistry
from .options import CacheOptions


class ClientConfig:
    """
    The ghost of a Client to connect and act as an agent on a platform.

    Other Parameters
    ----------------
    cache : :class:`CacheOptions`, optional
        Configuration for how the Client should cache certain API data.
    """

    def __init__(self, *, cache: CacheOptions = None) -> None:
        self.cache = cache or CacheOptions()
        self.event_registry: EventRegistry = EventRegistry()

    def with_events(self, events: EventRegistry) -> Self:
        self.event_registry = events
        return self
