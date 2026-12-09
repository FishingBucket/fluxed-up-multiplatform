__all__ = ["FluxerUser", "FluxerUserProfile"]


from fluxed_up import Platform
from fluxed_up.models.users import Discriminator, User, UserFlags, UserID, UserProfile
from fluxed_up.utils import Color

from ...common.http.route import Route, RouteMethod
from .channels import FluxerChannel
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..wire_models import WireChannel, WireUser, WireUserProfile, WireUserProfileFull
    from ..client import FluxerClient
    from fluxed_up import Channel


class FluxerUserProfile(UserProfile):
    __slots__ = (
        "_client",
        "_raw",
        "accent_color",
        "bio",
        "id",
        "pronouns",
    )

    platform = Platform.Fluxer

    def __init__(self, data: WireUserProfile, id: UserID, client: FluxerClient) -> None:
        self._client = client
        self._raw = data

        self.id = id
        self.bio = data["bio"] or ""
        self.pronouns = data["pronouns"] or ""
        self.accent_color = (
            Color(data["accent_color"]) if data["accent_color"] else None
        )
        self.bio = data["bio"] or ""

    def __eq__(self, other: object) -> bool:
        return isinstance(other, FluxerUserProfile) and self.id == other.id

    def __repr__(self) -> str:
        return f"FluxerUserProfile({self.id!r}, ...)"


class FluxerUser(User):
    __slots__ = (
        "_client",
        "_raw",
        "bot",
        "discriminator",
        "flags",
        "global_name",
        "id",
        "system",
        "username",
    )

    platform = Platform.Fluxer

    def __init__(self, data: WireUser, client: FluxerClient) -> None:
        self._client = client
        self._raw = data

        self.id = UserID(data["id"], Platform.Fluxer)
        self.username = data["username"]
        self.discriminator = Discriminator(data["discriminator"])
        self.global_name = data.get("global_name")
        self.flags = UserFlags(data["flags"])
        self.bot = data.get("bot", False)
        self.system = data.get("system", False)

    def __eq__(self, other: object) -> bool:
        return isinstance(other, FluxerUser) and self.id == other.id

    def __repr__(self) -> str:
        return f"FluxerUser({self.id!r}, ...)"

    async def get_dm(self) -> Channel:
        data: WireChannel = await self._client.net_client.http.request(
            Route(RouteMethod.POST, "/users/@me/channels"),
            json={
                "recipient_id": str(self.id),
            },
        )
        return FluxerChannel(data, self._client)

    async def get_profile(self) -> UserProfile:
        data: WireUserProfileFull = await self._client.net_client.http.request(
            Route(
                RouteMethod.GET,
                "/users/{target_id}/profile",
                target_id=str(self.id),
            )
        )
        return FluxerUserProfile(data["user_profile"], self.id, self._client)
