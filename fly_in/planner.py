import heapq


class PathPlanner:
    """Finds paths in a Graph."""
    def __init__(self, Graph) -> None:
        """Keep the graph that will be searched."""
        self.graph = Graph

    def shortest_path(graph, start, end):
        queue = [(0, 0, start)]
        best = {start: (0, 0)}
        previous = {}

        while queue:
            turns, priority, current = heapq.heappop(queue)
            if (turns, priority) > best[current]:
                continue
            if current == end:
                break
            for neighbor in graph.neighbors(current):
                new_turns = turns + neighbor.cost()

                new_priority = (
                    priority - 1
                    if neighbor.is_priority()
                    else priority
                )
                new_cost = (new_turns, new_priority)
                if neighbor.name not in best or new_cost < best[neighbor.name]:
                    best[neighbor.name] = new_cost
                    previous[neighbor.name] = current

                    heapq.heappush(
                        queue,
                        (new_turns, new_priority, neighbor.name)
                    )
        if end not in best:
            raise ValueError(f"No path from {start} to {end}")

        path = [end]

        while path[-1] != start:
            path.append(previous[path[-1]])
        path.reverse()

        return path, best[end]
