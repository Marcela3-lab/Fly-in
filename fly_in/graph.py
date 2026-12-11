
from fly_in.models import Connection, Zone


class Graph:
    """Represents an undirected graph of zones and connections."""

    def __init__(self) -> None:
        """Initialize the graph structures."""
        self.zones: dict[str, Zone] = {}
        self.connections: dict[frozenset[str], Connection] = {}
        self.adjacency: dict[str, list[str]] = {}

    def add_zone(self, zone: Zone) -> None:
        """
        Add a zone to the graph.

        Raises:
            ValueError: If a zone with the same name already exists.
        """
        name = zone.name

        if name in self.zones:
            raise ValueError(f"Duplicate zone: {name}")

        self.zones[name] = zone
        self.adjacency[name] = []

    def add_connection(self, conn: Connection) -> None:
        """
        Add a connection between two existing zones.

        Connections are bidirectional.

        Raises:
            ValueError: If either zone does not exist.
            ValueError: If the connection already exists.
        """
        a = conn.zone_a
        b = conn.zone_b

        for name in (a, b):
            if name not in self.zones:
                raise ValueError(f"Unknown zone in connection: {name}")

        key = frozenset((a, b))
        if key in self.connections:
            raise ValueError(f"Duplicate connection: {a}-{b}")

        self.connections[key] = conn

        self.adjacency[a].append(b)
        self.adjacency[b].append(a)

    def neighbors(self, name: str) -> list[Zone]:
        """
        Return the unblocked neighboring zones.

        Args:
            name: Name of the zone.

        Returns:
            A list of neighboring Zone objects that are not blocked.
        """
        resultado: list[Zone] = []

        for vizinho in self.adjacency[name]:
            if not self.zones[vizinho].is_blocked():
                resultado.append(self.zones[vizinho])

        return resultado

    def get_connection(self, a: str, b: str) -> Connection | None:
        """
        Return the connection between two zones.

        The order of the zone names does not matter.

        Args:
            a: Name of the first zone.
            b: Name of the second zone.

        Returns:
            The Connection object, or None if no connection exists.
        """
        return self.connections.get(frozenset((a, b)))
