__all__ = ["FluxerEventTranslator"]

from collections.abc import Callable, Coroutine

from fluxed_up.events import (
    BaseContext,
    Event,
    EventRegistry,
    OnConnectContext,
    OnReadyContext,
)

from ... import Platform
from ..common.gateway.common_client import GatewayDispatch
from .client import FluxerClient


class FluxerEventTranslator:
    def __init__(
        self,
        fluxer_client: FluxerClient,
        registry: EventRegistry,
        fire_event: Callable[[Event, BaseContext], Coroutine[None, None, None]],
    ) -> None:
        self.fluxer_client = fluxer_client
        self.registry: EventRegistry = registry
        self.fire_event = fire_event

    async def handle_dispatch(self, dispatch: GatewayDispatch) -> None:
        match dispatch.type:
            case "READY":
                await self.fire_event(
                    Event.CONNECT,
                    OnConnectContext(
                        Platform.Fluxer,
                        self.fluxer_client,
                        dispatch.d["session_id"],  # type: ignore
                    ),
                )
                if all(
                    gateway.session_id
                    for gateway in self.fluxer_client.net_client.gateways.values()
                ):
                    await self.fire_event(
                        Event.READY,
                        OnReadyContext(
                            Platform.Fluxer,
                            self.fluxer_client,
                            user,
                            user_profile,
                        ),
                    )
