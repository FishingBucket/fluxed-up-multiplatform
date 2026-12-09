__all__ = ["Member"]


from ..model import Model
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .guilds import GuildID
    from ..users import UserID


class Member(Model):
    """
    Represents a member of a guild for a platform.

    Attributes
    ----------
    id : :class:`UserID`
        The ID of the user.
    guild_id : :class:`GuildID`
        The ID of the guild that this member belongs to.
    nickname : str
        The nickname of the member in the guild.
    """

    id: UserID
    guild_id: GuildID
    nickname: str | None

    def __eq__(self, other: object) -> bool:
        return (
            isinstance(other, self.__class__)
            and self.id == other.id
            and self.guild_id == other.guild_id
        )

    def __repr__(self) -> str:
        return f"Member({self.id!r}, {self.guild_id!r})"
