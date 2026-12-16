"""Tests for my pretyy parsing."""

import pytest
from fly_in.parser import ParseError, parse


def test_easy_01() -> None:
    """Test the easy map 1"""
    g, n, s, e = parse('maps/easy/01_linear_path.txt')
    assert len(g.zones) == 4
    assert n == 2
    assert s == "start"
    assert e == "goal"


def test_easy_02() -> None:
    """Test the easy map 2"""
    g, n, s, e = parse('maps/easy/02_simple_fork.txt')
    assert len(g.zones) == 5
    assert n == 4
    assert s == "start"
    assert e == "goal"


def test_easy_03() -> None:
    """Test the easy map 3"""
    g, n, s, e = parse('maps/easy/03_basic_capacity.txt')
    assert len(g.zones) == 4
    assert n == 4
    assert s == "start"
    assert e == "goal"


def test_hard_01() -> None:
    """Test the hard map 1"""
    g, n, s, e = parse('maps/hard/01_maze_nightmare.txt')
    assert len(g.zones) == 17
    assert n == 8
    assert s == "start"
    assert e == "goal"


def test_hard_02() -> None:
    """Test the hard map 2"""
    g, n, s, e = parse('maps/hard/02_capacity_hell.txt')
    assert len(g.zones) == 15
    assert n == 12
    assert s == "start"
    assert e == "goal"


def test_hard_03() -> None:
    """Test the hard map 3"""
    g, n, s, e = parse('maps/hard/03_ultimate_challenge.txt')
    assert len(g.zones) == 31
    assert n == 15
    assert s == "start"
    assert e == "goal"


def test_medium_01() -> None:
    """Test the medium map 1"""
    g, n, s, e = parse('maps/medium/01_dead_end_trap.txt')
    assert len(g.zones) == 6
    assert n == 5
    assert s == "start"
    assert e == "goal"


def test_medium_02() -> None:
    """Test the medium map 2"""
    g, n, s, e = parse('maps/medium/02_circular_loop.txt')
    assert len(g.zones) == 7
    assert n == 6
    assert s == "start"
    assert e == "goal"


def test_medium_03() -> None:
    """Test the medium map 3"""
    g, n, s, e = parse('maps/medium/03_priority_puzzle.txt')
    assert len(g.zones) == 7
    assert n == 5
    assert s == "start"
    assert e == "goal"


VALID_MAP = """\
nb_drones: 2
start_hub: start 0 0
hub: middle 1 0
end_hub: goal 2 0
connection: start-middle
connection: middle-goal
"""


def write_map(tmp_path, content: str):
    """Create a temporary map file."""
    map_file = tmp_path / "test_map.txt"
    map_file.write_text(content, encoding="utf-8")
    return map_file


def assert_parse_error(tmp_path, content: str, message: str,
                       line: int | None = None) -> None:
    """Check that invalid map content raises ParseError."""
    map_file = write_map(tmp_path, content)

    with pytest.raises(ParseError) as exc_info:
        parse(str(map_file))

    error = str(exc_info.value)
    assert message.lower() in error.lower()

    if line is not None:
        assert f"Line {line}" in error

# --------------------------------------------------
# Invalid number of drones
# --------------------------------------------------


@pytest.mark.parametrize("value", ["-1", "0", "abc"])
def test_invalid_nb_drones(tmp_path, value):
    """Reject invalid number of drones."""
    content = VALID_MAP.replace("nb_drones: 2", f"nb_drones: {value}")

    assert_parse_error(tmp_path, content, "Line 1", 1)


# --------------------------------------------------
# Invalid zone types
# --------------------------------------------------

def test_invalid_zone_type(tmp_path):
    """Reject unknown zone types."""
    content = VALID_MAP.replace(
        "hub: middle 1 0",
        "hub: middle 1 0 [zone=rapida]"
    )

    assert_parse_error(tmp_path, content, "invalid zone type", 3)


# --------------------------------------------------
# Invalid zone capacities
# --------------------------------------------------

def test_zero_max_drones(tmp_path):
    """Reject zero maximum drone capacity."""
    content = VALID_MAP.replace(
        "hub: middle 1 0",
        "hub: middle 1 0 [max_drones=0]"
    )

    assert_parse_error(tmp_path, content, "must be positive", 3)


# --------------------------------------------------
# Invalid connections
# --------------------------------------------------

def test_duplicate_connection(tmp_path):
    """Reject duplicate connections in reverse order."""
    content = VALID_MAP + "connection: middle-start\n"

    assert_parse_error(tmp_path, content, "Line 7", 7)


def test_connection_to_unknown_hub(tmp_path):
    """Reject connections to nonexistent hubs."""
    content = VALID_MAP.replace(
        "connection: start-middle",
        "connection: start-unknown"
    )

    assert_parse_error(tmp_path, content, "Line 5", 5)


# --------------------------------------------------
# Invalid start and end hubs
# --------------------------------------------------

def test_duplicate_start_hub(tmp_path):
    """Reject duplicate start hubs."""
    content = VALID_MAP.replace(
        "hub: middle 1 0",
        "start_hub: another_start 1 0\nhub: middle 2 0"
    )

    assert_parse_error(tmp_path, content, "duplicate start_hub", 3)


def test_missing_end_hub(tmp_path):
    """Reject maps without an end hub."""
    content = VALID_MAP.replace(
        "end_hub: goal 2 0\n",
        ""
    ).replace(
        "connection: middle-goal\n",
        ""
    )

    assert_parse_error(tmp_path, content, "missing end_hub")


# --------------------------------------------------
# Invalid syntax
# --------------------------------------------------

def test_unclosed_bracket(tmp_path):
    """Reject unclosed zone attribute brackets."""
    content = VALID_MAP.replace(
        "hub: middle 1 0",
        "hub: middle 1 0 [zone=normal"
    )

    assert_parse_error(tmp_path, content, "unclosed bracket", 3)


def test_unknown_attribute_key(tmp_path):
    """Reject unknown attribute keys."""
    content = VALID_MAP.replace(
        "hub: middle 1 0",
        "hub: middle 1 0 [foo=1]"
    )

    assert_parse_error(tmp_path, content, "unknown key", 3)


# --------------------------------------------------
# Invalid files
# --------------------------------------------------

def test_empty_file(tmp_path):
    """Reject empty map files."""
    assert_parse_error(tmp_path, "", "missing nb_drones")


def test_missing_file(tmp_path):
    """Reject nonexistent map files."""
    missing_file = tmp_path / "does_not_exist.txt"

    with pytest.raises(ParseError) as exc_info:
        parse(str(missing_file))

    assert "cannot read file" in str(exc_info.value).lower()
