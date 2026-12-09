import asyncio
from typing import TYPE_CHECKING, cast

from dotenv import load_dotenv

from fluxed_up import Token
from fluxed_up.runtime.common.gateway.common_client import (
    CommonGatewayClient,
    IdentifyInformation,
)

if TYPE_CHECKING:
    from fluxed_up.runtime.common.gateway.common_client import (
        GatewayDispatch,
    )

load_dotenv()

AUTH = Token.from_env().get_token()


async def handle_dispatch(
    client: CommonGatewayClient, dispatch: GatewayDispatch
) -> None:
    print(dispatch)
    if dispatch.type == "MESSAGE_CREATE":
        data = cast(dict[str, str], dispatch.d)
        if data["content"] == "ping":
            print(client.latency)


async def main() -> None:
    client = CommonGatewayClient(
        AUTH,
        "wss://gateway.fluxer.com?v=1",
        IdentifyInformation("Python 3.14"),
        lambda data: handle_dispatch(client, data),
    )
    await client.handle_loop()


asyncio.run(main())
