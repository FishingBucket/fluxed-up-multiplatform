__all__ = ["JSON", "JSONObject"]

from collections.abc import Mapping, Sequence

type JSON = Mapping[str, JSON] | Sequence[JSON] | str | int | float | bool | None

type JSONObject = Mapping[str, JSON]