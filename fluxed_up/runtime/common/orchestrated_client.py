__all__ = ["OrchestratedClient"]

from abc import abstractmethod

from fluxed_up.client import Client

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .orchestator_client import OrchestratorClient
    from fluxed_up.models.users import User, UserID
    from fluxed_up import Channel, ChannelID, Guild, GuildID, Message, MessageRef, Platform


class OrchestratedClient(Client):
    def __init__(self, orchestrator: OrchestratorClient, platform: Platform) -> None:
        self.orchestrator = orchestrator
        self.platform = platform

    async def get_guild(self, guild_id: GuildID) -> Guild:
        if guild_id.platform is self.platform:
            return await self._get_guild(guild_id)
        else:
            return await self.orchestrator.get_guild(guild_id)

    @abstractmethod
    async def _get_guild(self, guild_id: GuildID) -> Guild:
        raise NotImplementedError

    async def get_channel(self, channel_id: ChannelID) -> Channel:
        if channel_id.platform is self.platform:
            return await self._get_channel(channel_id)
        else:
            return await self.orchestrator.get_channel(channel_id)

    @abstractmethod
    async def _get_channel(self, channel_id: ChannelID) -> Channel:
        raise NotImplementedError

    async def get_user(self, user_id: UserID) -> User:
        if user_id.platform is self.platform:
            return await self._get_user(user_id)
        else:
            return await self.orchestrator.get_user(user_id)

    @abstractmethod
    async def _get_user(self, user_id: UserID) -> User:
        raise NotImplementedError

    async def get_message(self, ref: MessageRef) -> Message:
        if ref.message.platform is self.platform:
            return await self._get_message(ref)
        else:
            return await self.orchestrator.get_message(ref)

    @abstractmethod
    async def _get_message(self, ref: MessageRef) -> Message:
        raise NotImplementedError
