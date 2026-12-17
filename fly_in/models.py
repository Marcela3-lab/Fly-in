from enum import Enum


class ZoneType(Enum):
    """
    Defines the possible types of zones.
    Each zone type is represented by a string value:

    - NORMAL: Standard zone with a movement cost of 1 turn (default).
    - BLOCKED: Inaccessible zone. Drones must not enter or pass through
      this zone. Any path using it is invalid.
    - RESTRICTED: A sensitive or dangerous zone. Movement to this zone
      costs 2 turns.
    - PRIORITY: A preferred zone. Movement to this zone costs 1 turn,
      but should be prioritized during pathfinding.
    """
    NORMAL = "normal"
    BLOCKED = "blocked"
    RESTRICTED = "restricted"
    PRIORITY = "priority"


class Zone:
    """
    Represents a zone in the map.

    Each zone has a name, coordinates (x, y), a zone type,
    an optional color and a maximum number of drones allowed.

    Attributes:
        name (str): The name or identifier of the zone.
        x (int): The horizontal coordinate of the zone.
        y (int): The vertical coordinate of the zone.
        zone_type (ZoneType): The type of zone. Defaults to NORMAL.
        color (str, optional): The color assigned to the zone.
        max_drones (int): Maximum number of drones allowed in the zone.
            Defaults to 1.

    Methods:
        cost(): Returns the movement cost of entering the zone.
            Restricted zones cost 2 turns; all other zones cost 1 turn.

        is_blocked(): Checks whether the zone is blocked.
            Returns True if the zone is BLOCKED, False otherwise.
    """
    def __init__(
            self,
            name: str,
            x: int,
            y: int,
            zone_type: ZoneType = ZoneType.NORMAL,
            color: str | None = None,
            max_drones: int = 1
    ) -> None:
        self.name = name
        self.x = x
        self.y = y
        self.zone_type = zone_type
        self.color = color
        self.max_drones = max_drones

    def cost(self) -> int:
        if self.zone_type == ZoneType.RESTRICTED:
            return 2
        else:
            return 1

    def is_blocked(self) -> bool:
        return self.zone_type == ZoneType.BLOCKED

    def is_priority(self) -> bool:
        """Return True if this zone is a priority zone."""
        return self.zone_type == ZoneType.PRIORITY


class Connection:
    """
    Represents a bidirectional connection (edge) between two zones.

    Connections are defined by two zone names in the format:
        connection: <name1>-<name2> [metadata]


    Attributes:
        zone_a (str): Name of the first zone connected.
        zone_b (str): Name of the second zone connected.
        max_link_capacity (int): Maximum number of drones that can
            traverse this connection simultaneously. Defaults to 1.

    Methods:
        other_end(nome): Returns the opposite zone in the connection.
            If the given zone matches zone_a, returns zone_b.
            If the given zone matches zone_b, returns zone_a.
            Raises ValueError if the zone is not part of the connection.
    """
    def __init__(self, zone_a: str, zone_b:
                 str, max_link_capacity: int = 1) -> None:
        self.zone_a: str = zone_a
        self.zone_b: str = zone_b
        self.max_link_capacity: int = max_link_capacity

    def other_end(self, name: str) -> str:
        if name == self.zone_a:
            return self.zone_b
        elif name == self.zone_b:
            return self.zone_a
        else:
            raise ValueError("This zone is not part of the connection")
