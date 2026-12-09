__all__ = ["FluxerMember"]

from fluxed_up import Platform
from fluxed_up.models.guilds import Member
from fluxed_up.models.users import UserID
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from fluxed_up.runtime.fluxer.wire_models import WireMember
    from fluxed_up.runtime.fluxer.client import FluxerClient
    from fluxed_up import GuildID


class FluxerMember(Member):
    __slots__ = ("_client", "_raw", "guild_id", "id", "nickname")

    id: UserID
    guild_id: GuildID
    nickname: str | None

    def __init__(
        self, data: WireMember, guild_id: GuildID, client: FluxerClient
    ) -> None:
        self._client = client
        self._raw = data

        self.guild_id = guild_id
        self.id = UserID(data["user"]["id"], Platform.Fluxer)
        self.nickname = data["nick"]
