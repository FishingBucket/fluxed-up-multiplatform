__all__ = ["EventRegistry"]

from collections import defaultdict
from collections.abc import Awaitable, Callable

from ..utils.metaprog import APIFunc
from .contexts import OnEditContext, OnGuildAvailable, OnMessageContext, OnReadyContext
from .events import Event

type EventCallback[**P] = APIFunc[P, Awaitable[None]] | Callable[P, Awaitable[None]]


class EventRegistry:
    """
    A registry for events.
    """

    def __init__(self) -> None:
        super().__init__()
        self.events: dict[Event, list[EventCallback[...]]] = defaultdict[  # type: ignore[explicit-any]
            Event, list[EventCallback[...]]
        ](list)

    def on_ready[CB: EventCallback[[OnReadyContext]]](self, cb: CB) -> CB:
        """
        Registers a callback to be called when the client is online and ready.
        """
        self.events[Event.READY].append(cb)
        return cb

    def on_message[CB: EventCallback[[OnMessageContext]]](self, cb: CB) -> CB:
        """
        Registers a callback to be called when the client receives a message.
        """
        self.events[Event.MESSAGE].append(cb)
        return cb

    def on_edit[CB: EventCallback[[OnEditContext]]](self, cb: CB) -> CB:
        """
        Registers a callback to be called when a message is edited.
        """
        self.events[Event.EDIT].append(cb)
        return cb

    def on_guild_available[CB: EventCallback[[OnGuildAvailable]]](self, cb: CB) -> CB:
        """
        Registers a callback to be called when a guild is made available to the client.
        """
        self.events[Event.GUILD_AVAILABLE].append(cb)
        return cb
