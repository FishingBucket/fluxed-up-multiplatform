__all__ = ["EventRegistry"]

from collections import defaultdict
from collections.abc import Callable, Coroutine

from .contexts import *
from .events import Event

type EventCallback[Context: BaseContext = BaseContext] = Callable[
    [Context], Coroutine[None, None, None]
]


class EventRegistry:
    """
    A registry for events.
    """

    def __init__(self) -> None:
        super().__init__()
        self.events: dict[Event, list[EventCallback]] = defaultdict(list)

    def on_connect[CB: EventCallback[OnConnectContext]](self, cb: CB) -> CB:
        """
        Registers a callback to be called when a shard connects to the gateway.
        """
        self.events[Event.CONNECT].append(cb)  # type: ignore[arg-type]
        return cb

    def on_ready[CB: EventCallback[OnReadyContext]](self, cb: CB) -> CB:
        """
        Registers a callback to be called when the client is online and ready, and when all shards received their ready events.
        """
        self.events[Event.READY].append(cb)  # type: ignore[arg-type]
        return cb

    def on_message[CB: EventCallback[OnMessageContext]](self, cb: CB) -> CB:
        """
        Registers a callback to be called when the client receives a message.
        """
        self.events[Event.MESSAGE].append(cb)  # type: ignore[arg-type]
        return cb

    def on_edit[CB: EventCallback[OnEditContext]](self, cb: CB) -> CB:
        """
        Registers a callback to be called when a message is edited.
        """
        self.events[Event.EDIT].append(cb)  # type: ignore[arg-type]
        return cb

    def on_guild_available[CB: EventCallback[OnGuildAvailable]](self, cb: CB) -> CB:
        """
        Registers a callback to be called when a guild is made available to the client.
        """
        self.events[Event.GUILD_AVAILABLE].append(cb)  # type: ignore[arg-type]
        return cb
