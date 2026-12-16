from fly_in.graph import Graph
from fly_in.models import Connection, Zone, ZoneType


class ParseError(Exception):
    """Error found while reading a map file."""

    def __init__(self, line: int, message: str) -> None:
        """Store the line number and the cause."""
        self.line = line
        self.message = message
        super().__init__(f"Line {line}: {message}")


def _to_positive_int(value: str, n: int, name: str) -> int:
    """Convert text to a positive integer or raise ParseError."""
    try:
        number = int(value)
    except ValueError:
        raise ParseError(n, f"{name} must be an integer") from None
    if number <= 0:
        raise ParseError(n, f"{name} must be positive")
    return number


def _parse_nb_drones(text: str, n: int) -> int:
    """Read the 'nb_drones: <number>' line."""
    if not text.startswith("nb_drones:"):
        raise ParseError(n, "first line must be nb_drones")
    value = text.split(":", 1)[1].strip()
    return _to_positive_int(value, n, "nb_drones")


def _split_metadata(value: str, n: int) -> tuple[str, str]:
    """Separate the main content from optional metadata."""
    i = value.find("[")

    if i == -1:
        return value, ""

    if not value.endswith("]"):
        raise ParseError(n, "unclosed bracket")

    body = value[:i].strip()
    meta_text = value[i+1:-1].strip()

    return body, meta_text


def _parse_metadata(text: str, n: int, kind: str) -> dict[str, str | int]:
    """
    Parses metadata text and validates its keys and values.

    Args:
        text: Metadata string containing key=value pairs.
        n: Line number associated with the metadata.
        kind: Metadata type ("zone" or "connection").

    Returns:
        A dictionary containing the parsed metadata.

    Raises:
        ParseError: If the metadata format or values are invalid.
    """
    valid_keys = {
        "zone": ["zone", "color", "max_drones"],
        "connection": ["max_link_capacity"]
    }

    result: dict[str, str | int] = {}

    for item in text.split():
        if "=" not in item:
            raise ParseError(n, "expected key=value")

        key, value = item.split("=", 1)

        if key not in valid_keys[kind]:
            raise ParseError(n, "unknown key")

        if key in result:
            raise ParseError(n, "duplicate key")

        if value == "":
            raise ParseError(n, "empty value")

        if key in ("max_drones", "max_link_capacity"):
            result[key] = _to_positive_int(value, n, key)
        else:
            result[key] = value

    return result


def _parse_zone(text: str, n: int, kind: str) -> Zone:
    """Read one zone line and return a Zone."""
    value = text.split(":", 1)[1].strip()
    body, meta_text = _split_metadata(value, n)
    parts = body.split()
    meta = _parse_metadata(meta_text, n, "zone")

    if len(parts) != 3:
        raise ParseError(n, f"invalid {kind} format")

    zone_name, x_text, y_text = parts
    if "-" in zone_name:
        raise ParseError(n, "invalid zone name, no dashes")

    try:
        x = int(x_text)
        y = int(y_text)
    except ValueError:
        raise ParseError(n, "coordinates must be integers") from None
    try:
        zone_type = ZoneType(str(meta.get("zone", "normal")))
    except ValueError:
        raise ParseError(n, f"invalid zone type: {meta['zone']}")
    color = str(meta["color"]) if "color" in meta else None

    max_drones = int(meta.get("max_drones", 1))
    if kind in ("start_hub", "end_hub"):
        max_drones = 1
    return Zone(zone_name, x, y, zone_type, color, max_drones)


def _parse_connection(text: str, n: int) -> Connection:
    """Read one connection line and return a Connection."""
    value = text.split(":", 1)[1].strip()

    body, meta_text = _split_metadata(value, n)
    connection = body.split("-")
    meta = _parse_metadata(meta_text, n, "connection")
    max_capacity = int(meta.get("max_link_capacity", 1))

    if len(connection) != 2:
        raise ParseError(n, "invalid connection format")

    zone1 = connection[0].strip()
    zone2 = connection[1].strip()

    if not zone1 or not zone2:
        raise ParseError(n, "missing zone name")

    return Connection(zone1, zone2, max_capacity)


def parse(path: str) -> tuple[Graph, int, str, str]:
    """Read a map file and return (graph, nb_drones, start, end)."""
    try:
        with open(path, "r", encoding="utf-8") as file:
            lines = file.readlines()
    except OSError:
        raise ParseError(0, f"cannot read file: {path}") from None

    graph = Graph()
    nb_drones: int | None = None
    start: str | None = None
    end: str | None = None

    for n, text in enumerate(lines, start=1):
        text = text.strip()
        if not text or text.startswith("#"):
            continue
        if nb_drones is None:
            nb_drones = _parse_nb_drones(text, n)
            continue
        zone: Zone | None = None
        conn: Connection | None = None

        if text.startswith("start_hub:"):
            if start is not None:
                raise ParseError(n, "duplicate start_hub")

            zone = _parse_zone(text, n, "start_hub")
            start = zone.name
        elif text.startswith("end_hub:"):
            if end is not None:
                raise ParseError(n, "duplicate end_hub")

            zone = _parse_zone(text, n, "end_hub")
            end = zone.name

        elif text.startswith("hub:"):
            zone = _parse_zone(text, n, "hub")

        elif text.startswith("connection:"):
            conn = _parse_connection(text, n)

        else:
            raise ParseError(n, "unknown line type")

        if zone is not None:
            try:
                graph.add_zone(zone)
            except ValueError as error:
                raise ParseError(n, str(error)) from None
        if conn is not None:
            try:
                graph.add_connection(conn)
            except ValueError as error:
                raise ParseError(n, str(error)) from None

    if nb_drones is None:
        raise ParseError(0, "missing nb_drones")
    if start is None:
        raise ParseError(0, "missing start_hub")
    if end is None:
        raise ParseError(0, "missing end_hub")
    return graph, nb_drones, start, end
