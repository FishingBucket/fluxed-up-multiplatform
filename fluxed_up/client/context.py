__all__ = ["SessionContext"]


from .cache import Caches


class SessionContext:
    """
    A container to hold data about the current session, as well as the singletons to use for this session.
    """

    caches: Caches
