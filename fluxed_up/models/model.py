__all__ = ["Model"]

from abc import ABC, abstractmethod
from typing import ClassVar, TYPE_CHECKING


if TYPE_CHECKING:
    from ..platform import Platform


class Model(ABC):
    """
    The basis of a platform model.
    """

    platform: ClassVar[Platform]

    @abstractmethod
    def __eq__(self, other: object) -> bool:
        raise NotImplementedError

    @abstractmethod
    def __repr__(self) -> str:
        raise NotImplementedError
