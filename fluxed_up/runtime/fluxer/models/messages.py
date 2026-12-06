__all__ = ["FluxerMessage"]

from collections.abc import Sequence
from datetime import datetime
from typing import NotRequired, TypedDict

from fluxed_up import Attachment, ChannelID, Embed, Message, MessageID, Platform
from fluxed_up.utils import Color

from ...common.http.route import RouteMethod
from ..client import FluxerClient
from .users import FluxerUser, WireUser  # noqa # i know WireUser isn't in all


class WireEmbed(TypedDict):
    title: NotRequired[str]
    description: NotRequired[str]
    url: NotRequired[str]
    timestamp: NotRequired[str]
    color: NotRequired[int]


class WireMessage(TypedDict):
    id: str
    channel_id: str
    author: WireUser
    content: str
    embeds: list[WireEmbed]
    attachments: list[WireAttachment]


class WireAttachment(TypedDict):
    id: str
    filename: str
    title: str | None
    description: str | None
    size: int
    url: str | None
    expires: str | None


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
        self._client = client
        self._raw = data

        self.id = MessageID(data["id"], Platform.Fluxer)
        self.channel_id = ChannelID(data["channel_id"], Platform.Fluxer)
        self.author = FluxerUser(data["author"], client)
        self.content = data["content"]
        self.embeds = [FluxerEmbed(e) for e in data["embeds"]]
        self.attachments = [FluxerAttachment(a, client) for a in data["attachments"]]

    def __eq__(self, other: object) -> bool:
        return isinstance(other, FluxerMessage) and self.id == other.id

    def __repr__(self) -> str:
        return f"FluxerMessage({self.ref!r}, ...)"
