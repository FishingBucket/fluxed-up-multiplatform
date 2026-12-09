__all__ = ["FluxerAttachment", "FluxerEmbed", "FluxerMessage", "MyFluxerMessage"]

from datetime import datetime
from typing import TYPE_CHECKING, cast

from fluxed_up import Attachment, ChannelID, Embed, Message, MessageID, Platform
from fluxed_up.exceptions import Forbidden, MissingPermissions
from fluxed_up.models.messages.messages import MyMessage
from fluxed_up.utils import Color
from fluxed_up.utils.metaprog import PERMISSIONS_DICT
from fluxed_up.utils.types import JSONObject

from ...common.http.route import Route, RouteMethod
from ...common.utils import convert_sequence_type

if TYPE_CHECKING:
    from collections.abc import Sequence

    from fluxed_up import File

    from ..client import FluxerClient
    from ..wire_models import WireAttachment, WireEmbed, WireMessage
    from .users import FluxerUser


class FluxerEmbed(Embed):
    __slots__ = ("_raw", "color", "description", "timestamp", "title", "url")

    color: Color | None
    description: str
    timestamp: datetime | None
    title: str
    url: str | None

    def __init__(self, data: WireEmbed) -> None:
        self._raw = data

        self.title = data.get("title", "")
        self.description = data.get("description", "")
        self.timestamp = (
            datetime.fromisoformat(data["timestamp"]) if "timestamp" in data else None
        )
        self.color = Color(data["color"]) if "color" in data else None
        self.url = data.get("url", None)

    def to_json(self) -> WireEmbed:
        d: WireEmbed = {}
        if self.title:
            d["title"] = self.title
        if self.description:
            d["description"] = self.description
        if self.url:
            d["url"] = self.url
        if self.timestamp:
            d["timestamp"] = self.timestamp.isoformat()
        if self.color:
            d["color"] = int(self.color)
        return d


class FluxerAttachment(Attachment):
    __slots__ = (
        "_client",
        "_raw",
        "description",
        "expires",
        "filename",
        "size",
        "title",
        "url",
    )

    description: str
    expires: datetime | None
    filename: str
    size: int
    title: str
    url: str | None

    def __init__(self, data: WireAttachment, client: FluxerClient) -> None:
        self._client = client
        self._raw = data

        self.description = data["description"] or ""
        self.expires = (
            datetime.fromisoformat(data["expires"]) if data["expires"] else None
        )
        self.filename = data["filename"] or ""
        self.size = data["size"]
        self.title = data["title"] or ""
        self.url = data["url"]

    async def read(self) -> bytes:
        if not self.url:
            raise FileNotFoundError("The URL field is None.")
        resp = await self._client.net_client.http.raw_request(RouteMethod.GET, self.url)
        if 400 <= resp.status < 500:
            raise FileNotFoundError("The location at the URL cannot be found.")
        data = await resp.read()
        if len(data) == self.size:
            return data
        raise ValueError(f"Obtained {len(data)} bytes, but expected {self.size} bytes.")


class FluxerMessage(Message):
    __slots__ = (
        "_client",
        "_raw",
        "attachments",
        "author",
        "channel_id",
        "content",
        "embeds",
        "id",
    )

    attachments: Sequence[FluxerAttachment]
    author: FluxerUser
    channel_id: ChannelID
    content: str
    embeds: Sequence[FluxerEmbed]
    id: MessageID

    platform = Platform.Fluxer

    def __init__(self, data: WireMessage, client: FluxerClient) -> None:
        from .users import FluxerUser

        self._client = client
        self._raw = data

        self.id = MessageID(data["id"], Platform.Fluxer)
        self.channel_id = ChannelID(data["channel_id"], Platform.Fluxer)
        self.author = FluxerUser(data["author"], client)
        self.content = data["content"]
        self.embeds = [FluxerEmbed(e) for e in data["embeds"]]
        self.attachments = [FluxerAttachment(a, client) for a in data["attachments"]]

    async def delete(self, *, audit_reason: str | None = None) -> None:
        try:
            await self._client.net_client.http.request(
                Route(
                    RouteMethod.DELETE,
                    "/channels/{channel_id}/messages/{message_id}",
                    channel_id=self.channel_id,
                    message_id=self.id,
                ),
                headers={"X-Audit-Log-Reason": audit_reason},
            )
        except Forbidden:
            raise MissingPermissions(
                PERMISSIONS_DICT[Message.delete, Platform.Fluxer]
            ) from None

    async def pin(self, *, audit_reason: str | None = None) -> None:
        try:
            await self._client.net_client.http.request(
                Route(
                    RouteMethod.PUT,
                    "/channels/{channel_id}/pins/{message_id}",
                    channel_id=self.channel_id,
                    message_id=self.id,
                ),
                headers={"X-Audit-Log-Reason": audit_reason},
            )
        except Forbidden:
            raise MissingPermissions(
                PERMISSIONS_DICT[Message.pin, Platform.Fluxer]
            ) from None

    async def unpin(self, *, audit_reason: str | None = None) -> None:
        try:
            await self._client.net_client.http.request(
                Route(
                    RouteMethod.DELETE,
                    "/channels/{channel_id}/pins/{message_id}",
                    channel_id=self.channel_id,
                    message_id=self.id,
                ),
                headers={"X-Audit-Log-Reason": audit_reason},
            )
        except Forbidden:
            raise MissingPermissions(
                PERMISSIONS_DICT[Message.unpin, Platform.Fluxer]
            ) from None

    async def suppress_embeds(self, *, audit_reason: str | None = None) -> None:
        try:
            await self._client.net_client.http.request(
                Route(
                    RouteMethod.PATCH,
                    "/channels/{channel_id}/messages/{message_id}",
                    channel_id=self.channel_id,
                    message_id=self.id,
                ),
                json={"flags": 4},
                headers={"X-Audit-Log-Reason": audit_reason},
            )
        except Forbidden:
            raise MissingPermissions(
                PERMISSIONS_DICT[Message.suppress_embeds, Platform.Fluxer]
            ) from None


class MyFluxerMessage(FluxerMessage, MyMessage):
    async def edit(
        self,
        content: str | None = None,
        *,
        embeds: Sequence[Embed] | None = None,
        files: Sequence[File] | None = None,
    ) -> MyFluxerMessage:
        d: WireMessage = {}  # type: ignore[typeddict-item]
        if content is not None:
            d["content"] = content
        if embeds is not None:
            converted_embeds = convert_sequence_type(embeds, FluxerEmbed)
            d["embeds"] = [embed.to_json() for embed in converted_embeds]
        if files is not None:
            raise NotImplementedError
        res: WireMessage = await self._client.net_client.http.request(
            Route(
                RouteMethod.PATCH,
                "/channels/{channel_id}/messages/{message_id}",
                channel_id=self.channel_id,
                message_id=self.id,
            ),
            json=cast(JSONObject, d),
        )
        return MyFluxerMessage(res, self._client)

    async def delete(self, *, audit_reason: str | None = None) -> None:
        await self._client.net_client.http.request(
            Route(
                RouteMethod.DELETE,
                "/channels/{channel_id}/messages/{message_id}",
                channel_id=self.channel_id,
                message_id=self.id,
            ),
            headers={"X-Audit-Log-Reason": audit_reason},
        )
