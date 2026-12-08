__all__ = ["FluxerChannel"]

from typing import cast

from fluxed_up import (
    Channel,
    ChannelID,
    ChannelType,
    Embed,
    File,
    GuildID,
    MessageID,
    Platform,
)
from fluxed_up.exceptions import Forbidden, MissingPermissions
from fluxed_up.utils.metaprog import PERMISSIONS_DICT
from fluxed_up.utils.types import JSONObject

from ...common.http.route import Route, RouteMethod
from ..client import FluxerClient
from ..wire_models import WireChannel, WireMessage
from .messages import FluxerMessage, MyFluxerMessage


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

    async def send_message(
        self,
        content: str,
        *,
        embeds: list[Embed] | None = None,
        files: list[File] | None = None,
    ) -> MyFluxerMessage:
        if embeds or files:
            raise NotImplementedError

        nonce = self._client.get_nonce()
        payload = {
            "nonce": nonce,
            "content": content,
        }
        data: WireMessage = await self._client.net_client.http.request(
            Route(
                RouteMethod.POST,
                "/channels/{channel_id}/messages",
                channel_id=self.id,
            ),
            json=cast(JSONObject, payload),
        )
        return MyFluxerMessage(data, self._client)

    async def get_message(self, message_id: MessageID) -> FluxerMessage:
        try:
            res: WireMessage = await self._client.net_client.http.request(
                Route(
                    RouteMethod.GET,
                    "/channels/{channel_id}/messages/{message_id}",
                    channel_id=self.id,
                    message_id=message_id,
                )
            )
            return FluxerMessage(res, self._client)
        except Forbidden:
            raise MissingPermissions(
                PERMISSIONS_DICT[Channel.get_message, Platform.Fluxer]
            ) from None
