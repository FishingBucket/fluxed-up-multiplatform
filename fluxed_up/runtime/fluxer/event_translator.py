__all__ = ["FluxerEventTranslator"]

from typing import TYPE_CHECKING, cast

from fluxed_up.events import (
    Event,
    OnConnectContext,
    OnGuildAvailable,
    OnReadyContext,
    OnMessageContext,
)
from .models.messages import FluxerMessage

from ... import GuildID, Platform
from .models.guilds import FluxerGuild
from .models.users import FluxerUser, FluxerUserProfile
from .wire_models import WireGuild, WireMessage

if TYPE_CHECKING:
    from collections.abc import Callable, Coroutine

    from fluxed_up.events import (
        BaseContext,
        EventRegistry,
    )

    from ..common.gateway.common_client import GatewayDispatch, ShardID
    from .client import FluxerClient


class FluxerEventTranslator:
    def __init__(
        self,
        fluxer_client: FluxerClient,
        registry: EventRegistry,
        fire_event: Callable[[Event, BaseContext], Coroutine[None, None, None]],
    ) -> None:
        self.fluxer_client = fluxer_client
        self.registry: EventRegistry = registry
        self.fire_event = fire_event
        self.guilds: dict[ShardID, list[GuildID]] = {}

    async def handle_dispatch(
        self, shard_id: ShardID, dispatch: GatewayDispatch
    ) -> None:
        print(dispatch)
        match dispatch.type:
            case "READY":
                user = FluxerUser(dispatch.d["user"], self.fluxer_client)  # type: ignore
                user_profile = FluxerUserProfile(
                    dispatch.d["user"],  # type: ignore
                    user.id,
                    self.fluxer_client,
                )
                guilds = [
                    GuildID(guild["id"], Platform.Fluxer)
                    for guild in cast(
                        list[dict[str, str]],
                        dispatch.d["guilds"],  # type: ignore
                    )
                ]
                self.guilds[shard_id] = guilds
                await self.fire_event(
                    Event.CONNECT,
                    OnConnectContext(
                        Platform.Fluxer,
                        self.fluxer_client,
                        dispatch.d["session_id"],  # type: ignore
                        user,
                        user_profile,
                        guilds,
                    ),
                )
                if all(
                    gateway.session_id
                    for gateway in self.fluxer_client.net_client.gateways.values()
                ):
                    await self.fire_event(
                        Event.READY,
                        OnReadyContext(
                            Platform.Fluxer,
                            self.fluxer_client,
                            user,
                            user_profile,
                            sum(len(v) for v in self.guilds.values()),
                        ),
                    )
            case "GUILD_CREATE":
                guild_dat: WireGuild = {  # type: ignore
                    "emojis": dispatch.d["emojis"],  # type: ignore
                    "stickers": dispatch.d["stickers"],  # type: ignore
                    "channels": dispatch.d["channels"],  # type: ignore
                    "roles": dispatch.d["roles"],  # type: ignore
                } | dispatch.d["properties"]  # type: ignore
                guild = FluxerGuild(
                    guild_dat,
                    self.fluxer_client,
                )
                await self.fire_event(
                    Event.GUILD_AVAILABLE,
                    OnGuildAvailable(Platform.Fluxer, self.fluxer_client, guild),
                )
            case "MESSAGE_CREATE":
                message = cast(WireMessage, dispatch.d)
                guild_id = GuildID(
                    dispatch.d["guild_id"],  # type: ignore
                    Platform.Fluxer,
                )
                await self.fire_event(
                    Event.MESSAGE,
                    OnMessageContext(
                        Platform.Fluxer,
                        self.fluxer_client,
                        FluxerMessage(message, self.fluxer_client),
                        guild_id,
                    )
                )
