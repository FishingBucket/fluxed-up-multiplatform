__all__ = [
    "BaseContext",
    "OnConnectContext",
    "OnEditContext",
    "OnGuildAvailable",
    "OnMessageContext",
    "OnReadyContext",
]

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..client.client import Client
    from ..models.guilds.guilds import Guild, GuildID
    from ..models.messages.messages import Message
    from ..models.users import User, UserProfile
    from ..platform import Platform


@dataclass(frozen=True, slots=True)
class BaseContext:
    platform: Platform
    client: Client


@dataclass(frozen=True, slots=True)
class OnConnectContext(BaseContext):
    session_id: str
    user: User
    user_profile: UserProfile
    guilds: list[GuildID]


@dataclass(frozen=True, slots=True)
class OnReadyContext(BaseContext):
    user: User
    user_profile: UserProfile
    guild_count: int


@dataclass(frozen=True, slots=True)
class OnMessageContext(BaseContext):
    message: Message
    guild_id: GuildID


@dataclass(frozen=True, slots=True)
class OnEditContext(BaseContext):
    message: Message


@dataclass(frozen=True, slots=True)
class OnGuildAvailable(BaseContext):
    guild: Guild
