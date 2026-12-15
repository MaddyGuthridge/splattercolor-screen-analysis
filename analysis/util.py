from collections.abc import Callable

type Predicate[T] = Callable[[T], bool]


def negate[T](filter: Predicate[T]) -> Predicate[T]:
    def inner(res: T):
        return not filter(res)

    return inner


def any_of[T](*filters: Predicate[T]) -> Predicate[T]:
    def inner(res: T):
        for f in filters:
            if f(res):
                return True

        return False

    return inner


def all_of[T](*filters: Predicate[T]) -> Predicate[T]:
    def inner(res: T):
        for f in filters:
            if not f(res):
                return False

        return True

    return inner
