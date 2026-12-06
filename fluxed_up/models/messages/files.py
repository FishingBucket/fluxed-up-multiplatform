__all__ = ["File"]

from io import BytesIO
from typing import Protocol

from ...platform import Platform


class File(Protocol):
    """
    Represents a file to be sent with a message. You want to use this for requests.

    Attributes
    ----------
    filename : str
        The file name of the File to be sent.
    data : bytes
        The data that this File contains.
    """

    filename: str
    data: bytes

