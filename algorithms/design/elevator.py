from collections import defaultdict
from enum import Enum, auto


class Direction(Enum):
    """Direction of elevator movement."""

    UP = auto()
    DOWN = auto()


class Elevator:
    """Elevator system using the LOOK sweep algorithm.

    Unlike SCAN, which always travels to the building's top or bottom floor,
    LOOK sweeps in the current direction only as far as the last pending
    pickup or active dropoff, then reverses direction.

    Pending pickups and active dropoffs are tracked separately so every
    passenger is boarded before their destination is visited. At each floor,
    passengers heading in the current direction board first; if no stops
    remain ahead, the elevator reverses and boards waiting riders going the
    opposite way.
    """

    def __init__(self, current_level: int, requests: set[tuple[int, int]]) -> None:
        self.current_level = current_level
        self.direction = Direction.UP
        self.pending: dict[int, list[int]] = defaultdict(list)
        self.dropoffs: set[int] = set()
        for src, dst in requests:
            if src != dst:
                self.pending[src].append(dst)

    def move(self) -> list[int]:
        """Process all requests in directional sweeps and return visited levels."""
        visited: list[int] = []

        # Invariant: pending and dropoffs stay disjoint by phase so dropoffs are visited only after boarding.
        while self.pending or self.dropoffs:
            arrived = False

            if self.current_level in self.dropoffs:
                self.dropoffs.remove(self.current_level)
                arrived = True

            if self._pickup(match_direction=True):
                arrived = True

            ahead = self._stops_ahead()
            if not ahead:
                self.direction = self._opposite(self.direction)
                if self._pickup(match_direction=False):
                    arrived = True
                ahead = self._stops_ahead()

            if arrived:
                visited.append(self.current_level)

            if ahead:
                self.current_level = min(ahead) if self.direction == Direction.UP else max(ahead)

        return visited

    def _pickup(self, match_direction: bool) -> bool:
        """Board waiting passengers at the current level."""
        if self.current_level not in self.pending:
            return False

        boarding: list[int] = []
        remaining: list[int] = []
        for dst in self.pending[self.current_level]:
            going_up = dst > self.current_level
            matches = (self.direction == Direction.UP) == going_up
            if not match_direction or matches:
                boarding.append(dst)
            else:
                remaining.append(dst)

        if remaining:
            self.pending[self.current_level] = remaining
        else:
            del self.pending[self.current_level]

        self.dropoffs.update(boarding)
        return bool(boarding)

    def _stops_ahead(self) -> list[int]:
        """Return candidate stop levels strictly ahead in the current direction."""
        stops = self.dropoffs | self.pending.keys()
        if self.direction == Direction.UP:
            return [level for level in stops if level > self.current_level]
        return [level for level in stops if level < self.current_level]

    def _opposite(self, direction: Direction) -> Direction:
        """Simple toggle for direction."""
        return Direction.DOWN if direction == Direction.UP else Direction.UP


def main() -> None:
    requests = {(4, 8), (7, 4), (6, 3), (8, 9), (1, 2)}
    elevator = Elevator(current_level=5, requests=requests)
    for level in elevator.move():
        print(f"Arrived at level: {level}")


if __name__ == "__main__":
    main()
