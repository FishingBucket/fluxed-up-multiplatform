__all__ = ["OrchestratorClient"]

from typing import TYPE_CHECKING

from fluxed_up.client.cache import Caches
from fluxed_up.client.context import SessionContext

if TYPE_CHECKING:
    from fluxed_up import (
        Channel,
        ChannelID,
        ClientConfig,
        Guild,
        GuildID,
        Message,
        MessageRef,
        Platform,
    )
    from fluxed_up.models.users import User, UserID
    from fluxed_up.models.intents import Intents
    from .orchestrated_client import OrchestratedClient


class OrchestratorClient:
    def __init__(self, intents: Intents, client_config: ClientConfig) -> None:
        self.platforms: dict[Platform, OrchestratedClient] = {}
        self.intents = intents
        self.client_config = client_config

        self.session: SessionContext = SessionContext(
            Caches.from_cache_options(client_config.cache)
        )

    def add_platform(self, platform: Platform, client: OrchestratedClient) -> None:
        self.platforms[platform] = client

    async def get_guild(self, guild_id: GuildID) -> Guild:
        return await self.platforms[guild_id.platform].get_guild(guild_id)

    async def get_channel(self, channel_id: ChannelID) -> Channel:
        return await self.platforms[channel_id.platform].get_channel(channel_id)

    async def get_user(self, user_id: UserID) -> User:
        return await self.platforms[user_id.platform].get_user(user_id)

    async def get_message(self, ref: MessageRef) -> Message:
        return await self.platforms[ref.message.platform].get_message(ref)
