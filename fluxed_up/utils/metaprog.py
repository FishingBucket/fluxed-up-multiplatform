__all__ = ["PERMISSIONS_DICT", "APIFunc", "require_permissions"]

from typing import TYPE_CHECKING, Protocol, cast

from ..platform import Platform

if TYPE_CHECKING:
    from collections.abc import Callable
    from ..models.permissions import Permissions


class PermissionsDict:
    """
    A dictionary that holds all required permissions for each function.
    """

    def __init__(self) -> None:
        self.__dict: dict[Callable, APIFunc] = {}  # type: ignore[type-arg]

    def add_func(self, func: APIFunc) -> None:  # type: ignore[type-arg]
        """
        Add a function to the permission dictionary.

        Parameters
        ----------
        func : APIFunc
            The function to add.
        """
        self.__dict[func] = func

    def __getitem__(self, item: Callable | tuple[Callable, Platform]) -> Permissions:  # type: ignore[type-arg]
        """
        Get a permission from the permission dictionary.

        Parameters
        ----------
        item : Callable | tuple[Callable, Platform]
            The item to get the permission from. If only a Callable is passed in, the platform is treated as :enum:mem:`Platform.Auto`.

        Returns
        -------
        :enum:`Permissions`
            The permissions that this function requires.
        """
        if isinstance(item, tuple):
            res = self.__dict[item[0]]
            platform = item[1]
            if platform is Platform.Auto:
                return res.permissions
            elif platform is Platform.Discord:
                return res.permissions_discord
            elif platform is Platform.Fluxer:
                return res.permissions_fluxer
        else:
            return self.__dict[item].permissions


PERMISSIONS_DICT = PermissionsDict()


class APIFunc[**P, T](Protocol):
    permissions: Permissions
    permissions_fluxer: Permissions
    permissions_discord: Permissions
    __call__: Callable[P, T]


def require_permissions[**P, T](
    permissions: Permissions,
    *,
    permissions_fluxer: Permissions | None = None,
    permissions_discord: Permissions | None = None,
) -> Callable[[Callable[P, T]], Callable[P, T]]:
    """
    Annotates an API function with the permissions it requires.

    Parameters
    ----------
    permissions : :class:`Permissions`
        The permissions that the API function requires for all platforms.

    Other Parameters
    ----------------
    permissions_fluxer : :class:`Permissions` | None, default=None
        Fluxer-specific permissions. Optional.
    permissions_discord : :class:`Permissions` | None, default=None
        Discord-specific permissions. Optional.

    Returns
    -------
    decorator
        A decorator to apply these annotations to the function.
    """
    permissions_fluxer = (
        (permissions | permissions_fluxer)
        if permissions_fluxer is not None
        else permissions
    )
    permissions_discord = (
        (permissions | permissions_discord)
        if permissions_discord is not None
        else permissions
    )

    def wrapper(func: Callable[P, T]) -> APIFunc[P, T]:
        new_func: APIFunc[P, T] = cast(APIFunc[P, T], func)
        new_func.permissions = permissions
        new_func.permissions_fluxer = permissions_fluxer
        new_func.permissions_discord = permissions_discord
        PERMISSIONS_DICT.add_func(new_func)
        return new_func

    return wrapper
