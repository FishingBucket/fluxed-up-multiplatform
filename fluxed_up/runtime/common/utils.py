__all__ = ["convert_sequence_type"]

from collections.abc import Sequence
from typing import cast


def convert_sequence_type[I, O](
    sequence: Sequence[I], assert_type: type[O]
) -> Sequence[O]:
    for item in sequence:
        if not isinstance(item, assert_type):
            raise TypeError(
                f"Expected {assert_type.__name__} but got {type(item).__name__}"
            )
    return cast(Sequence[O], sequence)
