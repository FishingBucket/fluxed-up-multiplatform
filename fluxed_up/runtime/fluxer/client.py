__all__ = ["FluxerClient"]

import asyncio

from fluxed_up import Platform
from fluxed_up.exceptions import GenericNotFound, ResourceNotFound

from ..common.http.route import Route, RouteMethod
from ..common.orchestrated_client import OrchestratedClient
from .event_translator import FluxerEventTranslator
from .models.channels import FluxerChannel
from .models.guilds import FluxerGuild
from .models.messages import FluxerMessage
from .models.users import FluxerUser
from .net_client import FluxerNetClient
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .wire_models import (
        WireChannel,
        WireGuild,
        WireMessage,
        WireUser,
    )
    from ..common.orchestator_client import OrchestratorClient
    from fluxed_up.models.users import UserID
    from fluxed_up.models.intents import Intents
    from fluxed_up.events import BaseContext, Event, EventRegistry
    from fluxed_up import ChannelID, Guild, GuildID, MessageRef
    from asyncio import Task


class FluxerClient(OrchestratedClient):
    def __init__(
        self,
        orchestrator: OrchestratorClient,
        registry: EventRegistry,
        intents: Intents,
    ) -> None:
        super().__init__(orchestrator, Platform.Fluxer)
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

    async def _get_guild(self, guild_id: GuildID) -> FluxerGuild:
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

    async def _get_channel(self, channel_id: ChannelID) -> FluxerChannel:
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

    async def _get_user(self, user_id: UserID) -> FluxerUser:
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

    async def _get_message(self, ref: MessageRef) -> FluxerMessage:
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
