__all__ = ["FluxerRole"]

from fluxed_up import Platform
from fluxed_up.models.guilds import Role, RoleID
from fluxed_up.utils import Color
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from fluxed_up.runtime.fluxer.wire_models import WireRole
    from fluxed_up.runtime.fluxer.client import FluxerClient


class FluxerRole(Role):
    __slots__ = ("_client", "_raw", "color", "id", "name")

    id: RoleID
    name: str
    color: Color

    def __init__(self, data: WireRole, client: FluxerClient) -> None:
        self._client = client
        self._raw = data

        self.id = RoleID(data["id"], Platform.Fluxer)
        self.name = data["name"]
        self.color = Color(data["color"])
