__all__ = ["FluxerNetClient"]

import sys
from asyncio import Task, create_task, sleep
from collections.abc import Callable, Coroutine
from math import ceil
from typing import Literal, TypedDict, cast

from fluxed_up import Token, __version__
from fluxed_up.exceptions import LimitExceeded
from fluxed_up.models.intents import Intents

from ..common.endpoints import Endpoints
from ..common.gateway.common_client import (
    CommonGatewayClient,
    GatewayDispatch,
    IdentifyInformation,
    ShardID,
)
from ..common.http.client import HTTPClient
from ..common.http.route import Route, RouteMethod
from .http.ratelimit import FluxerRateLimiter


class EndpointsDef(TypedDict):
    api_public: str
    gateway: str
    static_cdn: str
    media: str
    invite: str
    webapp: str


class WellKnown(TypedDict):
    api_code_version: Literal[1]
    endpoints: EndpointsDef


class GatewayData(TypedDict):
    url: str
    shards: int


class FluxerNetClient:
    """
    A network client that groups together the Fluxer HTTP and Fluxer Gateway clients.
    """

    def __init__(
        self,
        handle_dispatch: Callable[[GatewayDispatch], Coroutine[None, None, None]],
        intents: Intents,
    ) -> None:
        self.http: HTTPClient | None = None
        self.gateways: dict[ShardID, CommonGatewayClient] | None = None
        self.gateway_tasks: list[Task[None]] = []
        self.endpoints: Endpoints | None = None
        self.handle_dispatch = handle_dispatch
        self.intents = intents

    async def login(
        self,
        token: Token,
        base_url: str,
        user_agent: str | None = None,
        guilds_per_shard: int = 1000,
        shard_multiple: int = 1,
    ) -> None:
        if guilds_per_shard > 2500:
            raise LimitExceeded("guilds_per_shard", guilds_per_shard, 2500)

        if "." in token.get_token():  # this is a guess
            auth_string = "Bot " + token.get_token()
        else:
            auth_string = token.get_token()
        http = HTTPClient(
            auth_string,
            base_url,
            FluxerRateLimiter(),
            user_agent
            or f"fluxed-up-multiplatform[fluxer]/{__version__} ({sys.version}) {sys.platform}",
        )
        well_known: WellKnown = cast(
            WellKnown,
            await http.request(Route(RouteMethod.GET, "/.well-known/fluxer")),
        )
        http.base_url = (
            well_known["endpoints"]["api_public"].rstrip("/")
            + "/v"
            + str(well_known["api_code_version"])
        )

        gateway_info: GatewayData = cast(
            GatewayData, await http.request(Route(RouteMethod.GET, "/gateway/bot"))
        )
        gateways: dict[ShardID, CommonGatewayClient] = {}

        shards_base = gateway_info["shards"]
        shards = (
            ceil(shards_base * 1000 / guilds_per_shard / shard_multiple)
            * shard_multiple
        )
        for i in range(shards):
            shard_id = ShardID(i)
            shard = CommonGatewayClient(
                token.get_token(),
                well_known["endpoints"]["gateway"],
                IdentifyInformation(
                    "fluxed-up-multiplatform[fluxer]",
                    self.intents,
                    shard_id,
                    gateway_info["shards"],
                ),
                self.handle_dispatch,
            )
            gateways[shard_id] = shard

        self.http = http
        self.gateways = gateways

    async def start(self, batch: int = 30) -> None:
        # start the gateways now
        assert self.gateways
        assert self.http

        wait_seconds = 60 / 300  # seconds per identify
        for i, (shard_id, shard) in enumerate(self.gateways.items()):
            if i % batch == 0:
                await sleep(wait_seconds * batch)
            task = create_task(shard.handle_loop(), name=f"Shard {shard_id}")
            task.add_done_callback(lambda t: t.result())
            task.add_done_callback(lambda t: self.gateway_tasks.remove(t))
            self.gateway_tasks.append(
                task
            )

    async def close(self) -> None:
        assert self.gateways
        for shard in self.gateways.values():
            await shard.close()
