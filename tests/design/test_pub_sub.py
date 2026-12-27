from typing import Any

import pytest

from algorithms.design.pub_sub import PubSubBroker


@pytest.mark.design
def test_pub_sub_exact_and_wildcards() -> None:
    broker = PubSubBroker()
    received: dict[str, list[tuple[str, Any]]] = {"exact": [], "single": [], "multi": []}

    broker.subscribe("orders.created", lambda t, m: received["exact"].append((t, m)))
    broker.subscribe("orders.*", lambda t, m: received["single"].append((t, m)))
    broker.subscribe("orders.#", lambda t, m: received["multi"].append((t, m)))

    assert broker.publish("orders.created", 1) == 3
    assert broker.publish("orders.deleted", 2) == 2
    assert broker.publish("orders.us.created", 3) == 1
    assert broker.publish("orders", 4) == 1
    assert broker.publish("users.created", 5) == 0

    assert received["exact"] == [("orders.created", 1)]
    assert received["single"] == [("orders.created", 1), ("orders.deleted", 2)]
    assert received["multi"] == [
        ("orders.created", 1),
        ("orders.deleted", 2),
        ("orders.us.created", 3),
        ("orders", 4),
    ]


@pytest.mark.design
def test_pub_sub_unsubscribe_and_pruning() -> None:
    broker = PubSubBroker()
    events: list[tuple[str, Any]] = []
    sub_id = broker.subscribe("a.b.c", lambda t, m: events.append((t, m)))

    assert broker.publish("a.b.c", "hello") == 1
    assert broker.unsubscribe(sub_id) is True
    assert broker.unsubscribe(sub_id) is False
    assert broker.publish("a.b.c", "ignored") == 0
    assert events == [("a.b.c", "hello")]


@pytest.mark.design
def test_pub_sub_middle_multi_wildcard() -> None:
    broker = PubSubBroker()
    events: list[str] = []
    broker.subscribe("a.#.c", lambda t, _m: events.append(t))

    broker.publish("a.c", None)
    broker.publish("a.b.c", None)
    broker.publish("a.b.x.c", None)
    broker.publish("a.b.d", None)

    assert events == ["a.c", "a.b.c", "a.b.x.c"]


@pytest.mark.design
def test_pub_sub_validation() -> None:
    broker = PubSubBroker()
    with pytest.raises(ValueError):
        broker.subscribe("", lambda _t, _m: None)
    with pytest.raises(ValueError):
        broker.subscribe("orders..created", lambda _t, _m: None)
    with pytest.raises(ValueError):
        broker.publish("orders.*", 1)
    with pytest.raises(ValueError):
        broker.publish("", 1)
