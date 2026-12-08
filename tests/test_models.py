"""Tests for the models module."""

import pytest

from fly_in.models import Connection, Zone, ZoneType


def test_normal_cost_is_one() -> None:
    """A normal zone takes 1 turn to enter."""
    zone = Zone("A", 0, 0, ZoneType.NORMAL)
    assert zone.cost() == 1


def test_priority_cost_is_one() -> None:
    """A priority zone also takes 1 turn to enter."""
    zone = Zone("A", 0, 0, ZoneType.PRIORITY)
    assert zone.cost() == 1


def test_restricted_cost_is_two() -> None:
    """A restricted zone takes 2 turns to enter."""
    zone = Zone("A", 0, 0, ZoneType.RESTRICTED)
    assert zone.cost() == 2


def test_blocked_zone_is_blocked() -> None:
    """A blocked zone reports itself as blocked."""
    zone = Zone("A", 0, 0, ZoneType.BLOCKED)
    assert zone.is_blocked() is True


def test_normal_zone_is_not_blocked() -> None:
    """A normal zone is not blocked."""
    zone = Zone("A", 0, 0)
    assert zone.is_blocked() is False


def test_zone_defaults() -> None:
    """A zone with only name and coordinates uses the default values."""
    zone = Zone("A", 1, 2)
    assert zone.zone_type == ZoneType.NORMAL
    assert zone.color is None
    assert zone.max_drones == 1


def test_connection_default_capacity() -> None:
    """A connection without capacity allows 1 drone at a time."""
    conn = Connection("a", "b")
    assert conn.max_link_capacity == 1


def test_other_end_both_directions() -> None:
    """other_end returns the opposite zone from either side."""
    conn = Connection("a", "b")
    assert conn.other_end("a") == "b"
    assert conn.other_end("b") == "a"


def test_other_end_unknown_zone() -> None:
    """other_end raises ValueError for a zone outside the connection."""
    conn = Connection("a", "b")
    with pytest.raises(ValueError):
        conn.other_end("z")


def test_zone_type_from_text() -> None:
    """The map text converts directly into a ZoneType."""
    assert ZoneType("restricted") is ZoneType.RESTRICTED


def test_invalid_zone_type_text() -> None:
    """A type that is not one of the four raises ValueError."""
    with pytest.raises(ValueError):
        ZoneType("rapida")

    """Tests the project's classes and objects,
    such as Zone, Connection, and ZoneType.
    Verifies that the methods and behaviors
    function correctly."""
