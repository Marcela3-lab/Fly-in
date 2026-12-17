"""Tests for parser errors and for the values read from the maps."""

from pathlib import Path

import pytest

from fly_in.models import ZoneType
from fly_in.parser import ParseError, parse

BASE = (
    "nb_drones: 2\n"
    "start_hub: s 0 0\n"
    "hub: a 1 0\n"
    "end_hub: g 2 0\n"
    "connection: s-a\n"
    "connection: a-g\n"
)


def write_map(tmp_path: Path, content: str) -> str:
    """Write a map file and return its path."""
    file = tmp_path / "map.txt"
    file.write_text(content)
    return str(file)


def test_valid_base_map(tmp_path: Path) -> None:
    """The base map used by the error tests is valid."""
    graph, nb, start, end = parse(write_map(tmp_path, BASE))
    assert len(graph.zones) == 3
    assert (nb, start, end) == (2, "s", "g")


@pytest.mark.parametrize(
    "content, line, cause",
    [
        ("nb_drones: -1\n", 1, "positive"),
        ("nb_drones: 0\n", 1, "positive"),
        ("nb_drones: abc\n", 1, "integer"),
        ("nb_drones:\n", 1, "integer"),
        ("start_hub: s 0 0\n", 1, "nb_drones"),
        ("nb_drones: 1\nfoo: x 0 0\n", 2, "unknown line type"),
        ("nb_drones: 1\nstart_hub: s 0 0\nstart_hub: t 1 0\n", 3,
         "duplicate start_hub"),
        ("nb_drones: 1\nend_hub: g 0 0\nend_hub: h 1 0\n", 3,
         "duplicate end_hub"),
        ("nb_drones: 1\nhub: a 0\n", 2, "format"),
        ("nb_drones: 1\nhub: a x 0\n", 2, "coordinates"),
        ("nb_drones: 1\nhub: a 1.5 0\n", 2, "coordinates"),
        ("nb_drones: 1\nhub: a-b 0 0\n", 2, "dashes"),
        ("nb_drones: 1\nhub: a 0 0\nhub: a 1 0\n", 3, "Duplicate zone"),
        ("nb_drones: 1\nhub: a 0 0 [zone=rapida]\n", 2, "invalid zone type"),
        ("nb_drones: 1\nhub: a 0 0 [max_drones=0]\n", 2, "positive"),
        ("nb_drones: 1\nhub: a 0 0 [max_drones=x]\n", 2, "integer"),
        ("nb_drones: 1\nhub: a 0 0 [zone=normal\n", 2, "unclosed bracket"),
        ("nb_drones: 1\nhub: a 0 0 [foo=1]\n", 2, "unknown key"),
        ("nb_drones: 1\nhub: a 0 0 [zone=normal zone=blocked]\n", 2,
         "duplicate key"),
        ("nb_drones: 1\nhub: a 0 0 [zone]\n", 2, "key=value"),
        ("nb_drones: 1\nhub: a 0 0 [color=]\n", 2, "empty value"),
    ],
)
def test_zone_and_header_errors(
    tmp_path: Path, content: str, line: int, cause: str
) -> None:
    """Each bad line reports its line number and the cause."""
    with pytest.raises(ParseError, match=f"Line {line}") as info:
        parse(write_map(tmp_path, content))
    assert cause in str(info.value)


@pytest.mark.parametrize(
    "extra, line, cause",
    [
        ("connection: a-s\n", 7, "Duplicate connection"),
        ("connection: s-a\n", 7, "Duplicate connection"),
        ("connection: a-xyz\n", 7, "Unknown zone"),
        ("connection: a\n", 7, "connection format"),
        ("connection: a-b-c\n", 7, "connection format"),
        ("connection: -a\n", 7, "missing zone name"),
        ("connection: s-g [max_link_capacity=0]\n", 7, "positive"),
        ("connection: s-g [max_link_capacity=x]\n", 7, "integer"),
        ("connection: s-g [foo=1]\n", 7, "unknown key"),
        ("connection: s-g [max_link_capacity=2\n", 7, "unclosed bracket"),
    ],
)
def test_connection_errors(
    tmp_path: Path, extra: str, line: int, cause: str
) -> None:
    """Bad connections report their line number and the cause."""
    with pytest.raises(ParseError, match=f"Line {line}") as info:
        parse(write_map(tmp_path, BASE + extra))
    assert cause in str(info.value)


@pytest.mark.parametrize(
    "content, cause",
    [
        ("", "missing nb_drones"),
        ("# only a comment\n\n", "missing nb_drones"),
        ("nb_drones: 1\nend_hub: g 0 0\n", "missing start_hub"),
        ("nb_drones: 1\nstart_hub: s 0 0\n", "missing end_hub"),
    ],
)
def test_missing_pieces(tmp_path: Path, content: str, cause: str) -> None:
    """A map missing a required piece is refused."""
    with pytest.raises(ParseError, match=cause):
        parse(write_map(tmp_path, content))


def test_missing_file(tmp_path: Path) -> None:
    """A file that does not exist raises ParseError, not a crash."""
    with pytest.raises(ParseError, match="cannot read file"):
        parse(str(tmp_path / "nope.txt"))


def test_comments_and_blank_lines_ignored(tmp_path: Path) -> None:
    """Comments and blank lines do not change the result."""
    content = "# top\n\n" + BASE.replace("hub: a", "\n# note\nhub: a")
    graph, nb, _, _ = parse(write_map(tmp_path, content))
    assert len(graph.zones) == 3
    assert nb == 2


def test_metadata_in_any_order(tmp_path: Path) -> None:
    """Tags inside brackets can come in any order."""
    content = BASE.replace(
        "hub: a 1 0", "hub: a 1 0 [max_drones=3 color=red zone=restricted]"
    )
    graph, _, _, _ = parse(write_map(tmp_path, content))
    zone = graph.zones["a"]
    assert zone.zone_type is ZoneType.RESTRICTED
    assert zone.color == "red"
    assert zone.max_drones == 3


def test_start_hub_max_drones_is_ignored(tmp_path: Path) -> None:
    """max_drones on start_hub is not an error and has no effect."""
    content = BASE.replace(
        "start_hub: s 0 0", "start_hub: s 0 0 [max_drones=5]"
    )
    graph, _, _, _ = parse(write_map(tmp_path, content))
    assert graph.zones["s"].max_drones == 1


def test_negative_coordinates_are_valid(tmp_path: Path) -> None:
    """Coordinates may be negative."""
    content = BASE.replace("hub: a 1 0", "hub: a -1 -2")
    graph, _, _, _ = parse(write_map(tmp_path, content))
    assert (graph.zones["a"].x, graph.zones["a"].y) == (-1, -2)


def test_easy_03_values() -> None:
    """The capacities of easy map 3 are read correctly."""
    graph, _, _, _ = parse("maps/easy/03_basic_capacity.txt")
    assert graph.zones["bottleneck"].max_drones == 2
    assert graph.zones["wide_area"].max_drones == 3
    conn = graph.get_connection("start", "bottleneck")
    assert conn is not None
    assert conn.max_link_capacity == 4


def test_easy_02_values() -> None:
    """The fork map has a junction with 2 slots and 5 connections."""
    graph, _, _, _ = parse("maps/easy/02_simple_fork.txt")
    assert graph.zones["junction"].max_drones == 2
    assert graph.zones["path_b"].y == -1
    assert len(graph.connections) == 5


def test_medium_03_types() -> None:
    """Zone types of the priority puzzle are read correctly."""
    graph, _, _, _ = parse("maps/medium/03_priority_puzzle.txt")
    assert graph.zones["slow_path1"].zone_type is ZoneType.RESTRICTED
    assert graph.zones["fast_junction"].zone_type is ZoneType.PRIORITY
    assert graph.zones["slow_path2"].zone_type is ZoneType.NORMAL
    assert len(graph.connections) == 7
