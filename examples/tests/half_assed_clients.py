import asyncio
from typing import TYPE_CHECKING

from fluxed_up import ClientConfig, Token
from fluxed_up.events import EventRegistry
from fluxed_up.models.intents import Intents
from fluxed_up.runtime.common.orchestator_client import OrchestratorClient
from fluxed_up.runtime.fluxer.client import FluxerClient

if TYPE_CHECKING:
    from fluxed_up.events import (
        OnConnectContext,
        OnGuildAvailable,
        OnMessageContext,
        OnReadyContext,
    )

events = EventRegistry()


@events.on_connect
async def on_connect(context: OnConnectContext) -> None:
    print(f"{context.user.display_name} connected!")


@events.on_ready
async def on_ready(context: OnReadyContext) -> None:
    print(f"{context.user.display_name} ready!")
    context.client.user = context.user
    context.client.profile = context.user_profile
    context.client.config = config


@events.on_guild_available
async def on_guild_available(context: OnGuildAvailable) -> None:
    print(
        f"Guild {context.guild.name} is now available! Channels: {context.guild.channels}"
    )


@events.on_message
async def on_message(context: OnMessageContext) -> None:
    author = context.message.author
    content = context.message.content
    print(f"{author.display_name}: {content}")
    if content == "<@" + str(context.client.user.id) + ">":
        channel = await context.client.get_channel(context.message.channel_id)
        await channel.send_message(f"hello there! ping {context.client.latency:.3f}s")


intents = Intents.default()

config = ClientConfig()

orchestrator = OrchestratorClient(intents, config)
fluxer_client = FluxerClient(orchestrator, events, Intents.default())


async def main() -> None:
    try:
        await fluxer_client.net_client.login(
            Token.from_env(), "https://fluxer.com/api", "fluxed-up-multiplatform"
        )
        await fluxer_client.net_client.start()
        await fluxer_client.net_client.gather()
    finally:
        await fluxer_client.net_client.close()


asyncio.run(main())
