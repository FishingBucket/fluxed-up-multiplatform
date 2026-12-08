__all__ = ["Role", "RoleID"]

from abc import ABC

from ..model import Model
from ..snowflake import Snowflake


class RoleID(Snowflake):
    """
    A :class:`Snowflake` representing a role ID.
    """


class Role(Model):
    """
    Represents a role for a platform.
    """

    id: RoleID
    name: str

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Role) and self.id == other.id

    def __repr__(self) -> str:
        return f"Role({self.id})"
