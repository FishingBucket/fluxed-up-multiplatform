__all__ = ["JSON", "JSONObject", "SupportsStr"]

from collections.abc import Mapping, Sequence
from typing import Protocol, _ProtocolMeta, runtime_checkable

type JSON = Mapping[str, JSON] | Sequence[JSON] | str | int | float | bool | None

type JSONObject = Mapping[str, JSON]


class _SupportsStrMeta(_ProtocolMeta):
    def __instancecheck__(self, instance: object, /) -> bool:
        return (
            isinstance(instance, str)
            or instance.__class__.__str__ is not object.__str__
        )


@runtime_checkable
class SupportsStr(Protocol, metaclass=_SupportsStrMeta):
    """
    A protocol for objects that defines a custom ``__str__`` method.
    """

    def __str__(self) -> str: ...
