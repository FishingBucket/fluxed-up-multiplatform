from fluxed_up import ClientConfig, Token
from fluxed_up.events import EventRegistry, OnMessageContext, OnReadyContext
from fluxed_up.runtime import PlatformClientConfig, fluxer, runner

events = EventRegistry()


@events.on_ready
async def on_ready(ctx: OnReadyContext) -> None:
    print(f"{ctx.user} is ready!")


@events.on_message
async def on_message(ctx: OnMessageContext) -> None:
    if ctx.message.author.bot:
        return

    print(f"{ctx.message.author}: {ctx.message.content}")


client = ClientConfig().with_events(events)
fluxer_config = PlatformClientConfig(fluxer, Token.from_env())
runner.run_sync(client, (fluxer_config,))
