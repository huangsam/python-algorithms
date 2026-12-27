import heapq
from dataclasses import dataclass
from enum import IntEnum


class SpotSize(IntEnum):
    """Relative sizes for both parking spots and vehicles."""

    MOTORCYCLE = 1
    COMPACT = 2
    LARGE = 3


@dataclass(frozen=True, order=True)
class Spot:
    """A single parking spot ordered by floor then spot number."""

    floor: int
    number: int
    size: SpotSize


@dataclass(frozen=True)
class Vehicle:
    """A vehicle requesting parking."""

    plate: str
    size: SpotSize


@dataclass(frozen=True)
class Ticket:
    """Receipt issued when a vehicle is parked."""

    ticket_id: int
    plate: str
    spot: Spot


class ParkingLot:
    """Parking lot with smallest-fit, nearest-spot allocation.

    Available spots are partitioned by ``SpotSize`` into min-heaps ordered by
    ``(floor, number)``. Parking picks the smallest compatible size class that
    has an open spot (e.g. a motorcycle fits in a motorcycle, compact, or large
    spot, preferring the smallest) and pops the lowest-numbered spot in O(log n).
    """

    def __init__(self, spots: list[Spot]) -> None:
        self._available: dict[SpotSize, list[Spot]] = {size: [] for size in SpotSize}
        self._active_tickets: dict[int, Ticket] = {}
        self._parked_plates: set[str] = set()
        self._next_ticket_id = 1

        seen: set[tuple[int, int]] = set()
        for spot in spots:
            key = (spot.floor, spot.number)
            if key in seen:
                raise ValueError(f"duplicate spot location: floor={spot.floor}, number={spot.number}")
            seen.add(key)
            heapq.heappush(self._available[spot.size], spot)

    def park(self, vehicle: Vehicle) -> Ticket | None:
        """Assign the smallest, nearest available spot for ``vehicle``."""
        if vehicle.plate in self._parked_plates:
            raise ValueError(f"vehicle already parked: {vehicle.plate!r}")

        for size in SpotSize:
            if size >= vehicle.size and self._available[size]:
                spot = heapq.heappop(self._available[size])
                ticket = Ticket(ticket_id=self._next_ticket_id, plate=vehicle.plate, spot=spot)
                self._next_ticket_id += 1
                self._active_tickets[ticket.ticket_id] = ticket
                self._parked_plates.add(vehicle.plate)
                return ticket
        return None

    def leave(self, ticket_id: int) -> Spot:
        """Release the spot associated with ``ticket_id`` and return it."""
        ticket = self._active_tickets.pop(ticket_id, None)
        if ticket is None:
            raise KeyError(f"unknown or already closed ticket_id: {ticket_id}")
        self._parked_plates.remove(ticket.plate)
        heapq.heappush(self._available[ticket.spot.size], ticket.spot)
        return ticket.spot

    def available_count(self, size: SpotSize | None = None) -> int:
        """Return count of open spots, optionally filtered to one ``SpotSize``."""
        if size is not None:
            return len(self._available[size])
        return sum(len(heap) for heap in self._available.values())


def main() -> None:
    lot = ParkingLot(
        [
            Spot(floor=1, number=1, size=SpotSize.MOTORCYCLE),
            Spot(floor=1, number=2, size=SpotSize.COMPACT),
            Spot(floor=2, number=1, size=SpotSize.LARGE),
        ]
    )
    t1 = lot.park(Vehicle("MOTO-1", SpotSize.MOTORCYCLE))
    t2 = lot.park(Vehicle("MOTO-2", SpotSize.MOTORCYCLE))
    print(f"Parked: {t1}, {t2}")
    if t1 is not None:
        freed = lot.leave(t1.ticket_id)
        print(f"Freed: {freed}, available={lot.available_count()}")


if __name__ == "__main__":
    main()
