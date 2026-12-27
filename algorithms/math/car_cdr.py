from collections.abc import Callable
from typing import Any

Selector = Callable[[Any, Any], Any]
Pair = Callable[[Selector], Any]


def car(pair: Pair) -> Any:
    def get_first(x: Any, _: Any) -> Any:
        return x

    return pair(get_first)


def cdr(pair: Pair) -> Any:
    def get_last(_: Any, y: Any) -> Any:
        return y

    return pair(get_last)


def cons(a: Any, b: Any) -> Pair:
    def pair(f: Selector) -> Any:
        return f(a, b)

    return pair
