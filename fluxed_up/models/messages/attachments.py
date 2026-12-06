__all__ = ["Attachment"]

from typing import Protocol

from .files import File  # noqa # used for the documentation


class Attachment(Protocol):
    """
    Represents an attachment in a returning message. The capabilities of this class depends on the platform.

    If you want to send a file instead, use the :class:`File` class.

    Attributes
    ----------
    filename : str
        The file name of the attachment.
    title : str | None
        The title of the attachment displayed by the client.
    description : str | None
        The alt text of the attachment.
    url : str | None
        The URL of the attachment content. This is the signed URL and carries expiration and other metadata.
        On Fluxer, when the attachment expires, this field is set to ``None``.
    size : int
        The size of the data at the attachment in bytes.
    """

    filename: str
    title: str | None
    description: str | None
    url: str | None
    size: int

    async def read(self) -> bytes:
        """
        Reads the URL at the attachment and return a bytes representing the data at the attachment.

        Returns
        -------
        bytes
            The data obtained from the attachment.

        Raises
        ------
        :exc:`FileNotFoundError`
            If the URL at the attachment does not exist, or the URL is None.
        :exc:`ValueError`
            If the read result does not match the expected file size.
        """
        raise NotImplementedError
