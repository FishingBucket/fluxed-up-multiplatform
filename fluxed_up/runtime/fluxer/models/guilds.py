__all__ = ["FluxerGuild"]


from fluxed_up import Guild, GuildID, Platform
from fluxed_up.exceptions import (
    GenericNotFound,
    ResourceNotFound,
)
from fluxed_up.models.users import UserID

from ...common.http.route import Route, RouteMethod
from .channels import FluxerChannel
from .members import FluxerMember
from .roles import FluxerRole
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..wire_models import WireGuild, WireMember
    from ..client import FluxerClient
    from fluxed_up import ChannelID
    from collections.abc import Sequence


class FluxerGuild(Guild):
    __slots__ = ("_client", "_raw", "channels", "id", "name", "owner_id", "roles")

    id: GuildID
    name: str
    owner_id: UserID
    roles: Sequence[FluxerRole]
    channels: Sequence[FluxerChannel]

    def __init__(self, data: WireGuild, client: FluxerClient) -> None:
        self._client = client
        self._raw = data

        self.id = GuildID(data["id"], Platform.Fluxer)
        self.name = data["name"]
        self.owner_id = UserID(data["owner_id"], Platform.Fluxer)
        self.roles = [FluxerRole(role, client) for role in data["roles"]]
        self.channels = [FluxerChannel(channel, client) for channel in data["channels"]]

    async def get_channel(self, channel_id: ChannelID) -> FluxerChannel:
        return await self._client.get_channel(channel_id)  # type: ignore[return-value]

    async def me(self) -> FluxerMember:
        member: WireMember = await self._client.net_client.http.request(
            Route(
                RouteMethod.GET,
                "/guilds/{guild_id}/members/@me",
                guild_id=self.id,
            )
        )
        return FluxerMember(member, self.id, self._client)

    async def get_member(self, user_id: UserID) -> FluxerMember:
        try:
            member: WireMember = await self._client.net_client.http.request(
                Route(
                    RouteMethod.GET,
                    "/guilds/{guild_id}/members/{user_id}",
                    guild_id=self.id,
                    user_id=user_id,
                )
            )
            return FluxerMember(member, self.id, self._client)
        except GenericNotFound:
            raise ResourceNotFound("member", repr(user_id)) from None
