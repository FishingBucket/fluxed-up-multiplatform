__all__ = ["SessionContext"]

from dataclasses import dataclass

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .cache import Caches


@dataclass
class SessionContext:
    """
    A container to hold data about the current session, as well as the singletons to use for this session.
    """

    caches: Caches
