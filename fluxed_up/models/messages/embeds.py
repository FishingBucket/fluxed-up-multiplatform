__all__ = ["Embed"]


from typing import Protocol


class Embed(Protocol):
    """
    Represents an embed in a message. The capabilities of this class depends on the platform.

    Attributes
    ----------
    title : str
        The title of the Embed.
    description : str
        The description of the Embed.
    """

    title: str
    description: str
