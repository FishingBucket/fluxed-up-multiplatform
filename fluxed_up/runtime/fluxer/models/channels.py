__all__ = ["FluxerChannel"]

from typing import NotRequired, TypedDict, cast

from fluxed_up import (
    Channel,
    ChannelID,
    ChannelType,
    Embed,
    File,
    GuildID,
    Message,
    Platform,
)
from fluxed_up.runtime.common.http.route import Route, RouteMethod
from fluxed_up.runtime.fluxer.client import FluxerClient
from fluxed_up.runtime.fluxer.models.messages import FluxerMessage
from fluxed_up.utils.types import JSONObject


class WireChannel(TypedDict):
    id: str
    type: int
    guild_id: NotRequired[str]
    name: NotRequired[str]
    topic: NotRequired[str]
    position: NotRequired[int]
    parent_id: NotRequired[str]


class FluxerChannel(Channel):
    __slots__ = (
        "_client",
        "_raw",
        "description",
        "guild_id",
        "id",
        "name",
        "parent_id",
        "position",
        "type",
    )

    platform = Platform.Fluxer

    def __init__(self, data: WireChannel, client: FluxerClient) -> None:
        self._client = client
        self._raw = data

        self.description = data.get("topic", "")
        self.guild_id = (
            GuildID(data["guild_id"], Platform.Fluxer) if "guild_id" in data else None
        )
        self.id = ChannelID(data["id"], Platform.Fluxer)
        self.name = data.get("name", "")
        self.parent_id = (
            ChannelID(data["parent_id"], Platform.Fluxer)
            if "parent_id" in data
            else None
        )
        self.position = data.get("position", 0)
        self.type = ChannelType(data["type"])

    def __eq__(self, other: object) -> bool:
        return isinstance(other, FluxerChannel) and self.id == other.id

    def __repr__(self) -> str:
        return f"FluxerChannel({self.id!r}, ...)"

    async def send_message(
        self,
        content: str,
        *,
        embeds: list[Embed] | None = None,
        files: list[File] | None = None,
    ) -> Message:
        if embeds or files:
            raise NotImplementedError

        nonce = self._client.get_nonce()
        payload = {
            "nonce": nonce,
            "content": content,
        }
        data = await self._client.net_client.http.request(
            Route(
                RouteMethod.POST,
                "/channels/{channel_id}/messages",
                channel_id=str(self.id),
            ),
            json=cast(JSONObject, payload),
        )
        return FluxerMessage(data, self._client)  # type: ignore[arg-type]
