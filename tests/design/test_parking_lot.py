import pytest

from algorithms.design.parking_lot import ParkingLot, Spot, SpotSize, Vehicle


@pytest.mark.design
def test_parking_lot_smallest_fit_and_nearest() -> None:
    lot = ParkingLot(
        [
            Spot(floor=2, number=1, size=SpotSize.COMPACT),
            Spot(floor=1, number=5, size=SpotSize.COMPACT),
            Spot(floor=1, number=1, size=SpotSize.LARGE),
        ]
    )

    t1 = lot.park(Vehicle("CAR-1", SpotSize.COMPACT))
    assert t1 is not None
    assert (t1.spot.floor, t1.spot.number, t1.spot.size) == (1, 5, SpotSize.COMPACT)

    # Next compact car still prefers floor 2 compact over floor 1 large (smallest-fit).
    t2 = lot.park(Vehicle("CAR-2", SpotSize.COMPACT))
    assert t2 is not None
    assert (t2.spot.floor, t2.spot.number, t2.spot.size) == (2, 1, SpotSize.COMPACT)

    # Spill over to large spot when no compact spots remain.
    t3 = lot.park(Vehicle("MOTO-1", SpotSize.MOTORCYCLE))
    assert t3 is not None
    assert t3.spot.size == SpotSize.LARGE

    # Lot is now full.
    assert lot.park(Vehicle("BUS-1", SpotSize.LARGE)) is None
    assert lot.available_count() == 0


@pytest.mark.design
def test_parking_lot_leave_reuses_nearest_spot() -> None:
    lot = ParkingLot(
        [
            Spot(floor=1, number=1, size=SpotSize.COMPACT),
            Spot(floor=1, number=2, size=SpotSize.COMPACT),
        ]
    )

    t1 = lot.park(Vehicle("A", SpotSize.COMPACT))
    t2 = lot.park(Vehicle("B", SpotSize.COMPACT))
    assert t1 is not None and t2 is not None
    assert t1.spot.number == 1

    lot.leave(t1.ticket_id)
    assert lot.available_count(SpotSize.COMPACT) == 1

    t3 = lot.park(Vehicle("C", SpotSize.COMPACT))
    assert t3 is not None
    assert t3.spot.number == 1


@pytest.mark.design
def test_parking_lot_validation() -> None:
    with pytest.raises(ValueError):
        ParkingLot([Spot(1, 1, SpotSize.COMPACT), Spot(1, 1, SpotSize.LARGE)])

    lot = ParkingLot([Spot(1, 1, SpotSize.COMPACT)])
    ticket = lot.park(Vehicle("DUP", SpotSize.COMPACT))
    assert ticket is not None

    with pytest.raises(ValueError, match="already parked"):
        lot.park(Vehicle("DUP", SpotSize.COMPACT))

    lot.leave(ticket.ticket_id)
    with pytest.raises(KeyError):
        lot.leave(ticket.ticket_id)
