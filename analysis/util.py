from collections.abc import Callable
from typing import TypedDict

type Predicate[T] = Callable[[T], bool]


# Thanks for the advice, PEP827!
class BaseTypedDict(TypedDict): ...


def complement[T](filter: Predicate[T]) -> Predicate[T]:
    """
    Complement of the given predicate (ie "not operator")
    """
    def inner(res: T):
        return not filter(res)

    return inner


def union[T](*filters: Predicate[T]) -> Predicate[T]:
    """
    Union of the given predicates (ie "or operator")
    """
    def inner(res: T):
        for f in filters:
            if f(res):
                return True

        return False

    return inner


def intersection[T](*filters: Predicate[T]) -> Predicate[T]:
    """
    Intersection of the given predicates (ie "and operator")
    """
    def inner(res: T):
        for f in filters:
            if not f(res):
                return False

        return True

    return inner


def has_reported[T: BaseTypedDict](*keys: str) -> Predicate[T]:
    """
    Used to filter out non-responses for the given keys.

    This keeps a response if all of the given keys are non-None values.
    """
    def inner(res: T):
        for k in keys:
            if res[k] is None:
                return False
        return True

    return inner
