__all__ = ["Cache", "Caches"]

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..models.channels.channels import Channel, ChannelID
    from ..models.guilds.guilds import Guild, GuildID
    from ..models.guilds.members import Member
    from ..models.messages.messages import Message, MessageRef
    from ..models.users import User, UserID
    from .options import CacheOptions


class Cache[K, V]:
    def __init__(self, max: int) -> None:
        self.max = max
        self.cache: dict[K, V] = {}

    def put(self, key: K, value: V) -> None:
        self.cache[key] = value
        if self.max != -1 and len(self.cache) > self.max:
            self.cache.pop(next(iter(self.cache)))

    def __setitem__(self, key: K, value: V) -> None:
        self.put(key, value)

    def contains(self, key: K) -> bool:
        return key in self.cache

    def __contains__(self, key: K) -> bool:
        return key in self.cache

    def get(self, key: K) -> V:
        return self.cache[key]

    def __getitem__(self, key: K) -> V:
        return self.cache[key]


@dataclass(kw_only=True)
class Caches:
    messages: Cache[MessageRef, Message]
    members: Cache[UserID, Member]
    users: Cache[UserID, User]
    guilds: Cache[GuildID, Guild]
    channels: Cache[ChannelID, Channel]

    @classmethod
    def from_cache_options(cls, options: CacheOptions) -> Caches:
        return cls(
            messages=Cache(options.messages.max),
            members=Cache(options.members.max),
            users=Cache(options.users.max),
            guilds=Cache(options.guilds.max),
            channels=Cache(options.channels.max),
        )
