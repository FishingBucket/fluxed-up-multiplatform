__all__ = ["FluxerClient"]

import asyncio
from asyncio import Task

from fluxed_up import Channel, ChannelID, Guild, GuildID, Message, MessageRef
from fluxed_up.client import Client
from fluxed_up.events import BaseContext, Event, EventRegistry
from fluxed_up.models.intents import Intents
from fluxed_up.models.users import User, UserID
from fluxed_up.runtime.fluxer.event_translator import FluxerEventTranslator
from fluxed_up.runtime.fluxer.net_client import FluxerNetClient


class FluxerClient(Client):
    def __init__(self, registry: EventRegistry, intents: Intents) -> None:
        self.registry = registry
        self.event_translator = FluxerEventTranslator(
            self, self.registry, self.__fire_event
        )
        self.net_client = FluxerNetClient(
            self.event_translator.handle_dispatch, intents
        )
        self.dispatch_tasks: list[Task[None]] = []
        self.nonce = 0

    async def __fire_event(self, event: Event, context: BaseContext) -> None:
        callbacks = self.registry.events[event]
        for callback in callbacks:
            task = asyncio.create_task(callback(context))
            task.add_done_callback(lambda t: self.dispatch_tasks.remove(t))
            task.add_done_callback(lambda t: t.result())
            self.dispatch_tasks.append(task)

    def get_nonce(self) -> int:
        self.nonce += 1
        return self.nonce

    @property
    def latency(self) -> float:
        return self.net_client.get_latency()

    async def get_http_latency(self) -> float:
        return await self.net_client.get_http_latency()

    @property
    def guilds(self) -> list[Guild]:
        pass

    async def get_guild(self, guild_id: GuildID) -> Guild:
        pass

    async def get_channel(self, channel_id: ChannelID) -> Channel:
        pass

    async def get_user(self, user_id: UserID) -> User:
        pass

    async def get_message(self, ref: MessageRef) -> Message:
        pass
