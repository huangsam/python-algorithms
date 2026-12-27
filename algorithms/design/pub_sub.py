from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

Subscriber = Callable[[str, Any], None]


@dataclass
class _TopicNode:
    children: dict[str, "_TopicNode"] = field(default_factory=dict)
    subscribers: dict[int, Subscriber] = field(default_factory=dict)


class PubSubBroker:
    """In-memory topic-based Pub/Sub broker with wildcard matching.

    Topics are dot-separated segments (e.g. ``orders.us.created``).
    Subscriptions are stored in a segment trie supporting:
    - Exact segment matches (``orders.created``)
    - ``*`` to match exactly one segment (``orders.*``)
    - ``#`` to match zero or more segments (``orders.#``)
    """

    def __init__(self) -> None:
        self._root = _TopicNode()
        self._subscriptions: dict[int, tuple[str, ...]] = {}
        self._next_id = 1

    def subscribe(self, pattern: str, callback: Subscriber) -> int:
        """Subscribe ``callback`` to ``pattern`` and return a subscription ID."""
        if not pattern:
            raise ValueError("pattern must be non-empty")
        segments = tuple(pattern.split("."))
        if any(seg == "" for seg in segments):
            raise ValueError(f"invalid topic pattern: {pattern!r}")

        node = self._root
        for seg in segments:
            node = node.children.setdefault(seg, _TopicNode())

        sub_id = self._next_id
        self._next_id += 1
        node.subscribers[sub_id] = callback
        self._subscriptions[sub_id] = segments
        return sub_id

    def unsubscribe(self, sub_id: int) -> bool:
        """Remove a subscription by ID; return True if it existed."""
        segments = self._subscriptions.pop(sub_id, None)
        if segments is None:
            return False

        path: list[tuple[_TopicNode, str]] = []
        node = self._root
        for seg in segments:
            path.append((node, seg))
            node = node.children[seg]
        node.subscribers.pop(sub_id, None)

        # Prune now-empty trie nodes back up toward the root.
        for parent, seg in reversed(path):
            child = parent.children[seg]
            if not child.subscribers and not child.children:
                del parent.children[seg]
            else:
                break
        return True

    def publish(self, topic: str, message: Any) -> int:
        """Deliver ``message`` to all matching subscribers and return delivery count."""
        if not topic:
            raise ValueError("topic must be non-empty")
        segments = topic.split(".")
        if any(seg == "" or seg in ("*", "#") for seg in segments):
            raise ValueError(f"invalid publish topic: {topic!r}")

        matched: dict[int, Subscriber] = {}
        self._collect(self._root, segments, 0, matched)
        for callback in matched.values():
            callback(topic, message)
        return len(matched)

    def _collect(
        self,
        node: _TopicNode,
        segments: list[str],
        index: int,
        matched: dict[int, Subscriber],
    ) -> None:
        # Invariant: '#' at node spans zero or more segments, so next_index covers index..len(segments).
        multi_wildcard = node.children.get("#")
        if multi_wildcard is not None:
            for next_index in range(index, len(segments) + 1):
                self._collect(multi_wildcard, segments, next_index, matched)

        if index == len(segments):
            matched.update(node.subscribers)
            return

        seg = segments[index]
        exact = node.children.get(seg)
        if exact is not None:
            self._collect(exact, segments, index + 1, matched)

        single_wildcard = node.children.get("*")
        if single_wildcard is not None:
            self._collect(single_wildcard, segments, index + 1, matched)


def main() -> None:
    broker = PubSubBroker()
    broker.subscribe("orders.*", lambda topic, msg: print(f"[single] {topic}: {msg}"))
    broker.subscribe("orders.#", lambda topic, msg: print(f"[multi] {topic}: {msg}"))
    broker.publish("orders.created", {"id": 1})
    broker.publish("orders.us.shipped", {"id": 2})


if __name__ == "__main__":
    main()
