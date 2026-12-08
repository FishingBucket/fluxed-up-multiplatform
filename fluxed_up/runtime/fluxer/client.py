__all__ = ["FluxerClient"]

import asyncio
from asyncio import Task

from fluxed_up import ChannelID, Guild, GuildID, MessageRef
from fluxed_up.client import Client
from fluxed_up.events import BaseContext, Event, EventRegistry
from fluxed_up.exceptions import GenericNotFound, ResourceNotFound
from fluxed_up.models.intents import Intents
from fluxed_up.models.users import UserID

from ..common.http.route import Route, RouteMethod
from .event_translator import FluxerEventTranslator
from .models.channels import FluxerChannel
from .models.guilds import FluxerGuild
from .models.messages import FluxerMessage
from .models.users import FluxerUser
from .net_client import FluxerNetClient
from .wire_models import (
    WireChannel,
    WireGuild,
    WireMessage,
    WireUser,
)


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
        return []  # todo

    async def get_guild(self, guild_id: GuildID) -> FluxerGuild:
        try:
            guild: WireGuild = await self.net_client.http.request(
                Route(
                    RouteMethod.GET,
                    "/guilds/{guild_id}",
                    guild_id=guild_id,
                )
            )
            return FluxerGuild(guild, self)
        except GenericNotFound:
            raise ResourceNotFound("guild", repr(guild_id)) from None

    async def get_channel(self, channel_id: ChannelID) -> FluxerChannel:
        try:
            channel: WireChannel = await self.net_client.http.request(
                Route(
                    RouteMethod.GET,
                    "/channels/{channel_id}",
                    channel_id=channel_id,
                )
            )
            return FluxerChannel(channel, self)
        except GenericNotFound:
            raise ResourceNotFound("channel", repr(channel_id)) from None

    async def get_user(self, user_id: UserID) -> FluxerUser:
        try:
            user: WireUser = await self.net_client.http.request(
                Route(
                    RouteMethod.GET,
                    "/users/{user_id}",
                    user_id=user_id,
                )
            )
            return FluxerUser(user, self)
        except GenericNotFound:
            raise ResourceNotFound("user", repr(user_id)) from None

    async def get_message(self, ref: MessageRef) -> FluxerMessage:
        try:
            message: WireMessage = await self.net_client.http.request(
                Route(
                    RouteMethod.GET,
                    "/channels/{channel_id}/messages/{message_id}",
                    channel_id=ref.channel,
                    message_id=ref.message,
                )
            )
            return FluxerMessage(message, self)
        except GenericNotFound:
            raise ResourceNotFound("message", repr(ref)) from None
