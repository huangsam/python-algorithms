from collections.abc import Callable
from typing import Any


def car(pair: Callable[[Callable[[Any, Any], Any]], Any]) -> Any:
    def get_first(x: Any, _: Any) -> Any:
        return x

    return pair(get_first)


def cdr(pair: Callable[[Callable[[Any, Any], Any]], Any]) -> Any:
    def get_last(_: Any, y: Any) -> Any:
        return y

    return pair(get_last)


def cons(a: Any, b: Any) -> Callable[[Callable[[Any, Any], Any]], Any]:
    def pair(f: Callable[[Any, Any], Any]) -> Any:
        return f(a, b)

    return pair
