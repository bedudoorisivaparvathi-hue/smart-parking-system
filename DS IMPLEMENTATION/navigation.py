# =====================================================
# GRAPH + BFS
# VEHICLE NAVIGATION TO PARKING SLOT
# =====================================================

from collections import deque


# Parking Graph
parking_graph = {

    "ENTRY": ["A1", "A2"],

    "A1": ["ENTRY", "A2", "A6"],
    "A2": ["ENTRY", "A1", "A3", "A7"],
    "A3": ["A2", "A4", "A8"],
    "A4": ["A3", "A5", "A9"],
    "A5": ["A4", "A10"],

    "A6": ["A1", "A7", "B1"],
    "A7": ["A2", "A6", "A8", "B2"],
    "A8": ["A3", "A7", "A9", "B3"],
    "A9": ["A4", "A8", "A10", "B4"],
    "A10": ["A5", "A9", "B5"],

    "B1": ["A6", "B2", "B6"],
    "B2": ["A7", "B1", "B3", "B7"],
    "B3": ["A8", "B2", "B4", "B8"],
    "B4": ["A9", "B3", "B5", "B9"],
    "B5": ["A10", "B4", "B10"],

    "B6": ["B1", "B7"],
    "B7": ["B2", "B6", "B8"],
    "B8": ["B3", "B7", "B9"],
    "B9": ["B4", "B8", "B10"],
    "B10": ["B5", "B9"]
}


# =====================================================
# BFS SHORTEST PATH
# =====================================================

def bfs(start, destination):

    if start == destination:

        return [start]


    visited = set()

    queue = deque()


    queue.append(
        (start, [start])
    )


    while queue:

        current, path = queue.popleft()


        if current == destination:

            return path


        if current not in visited:

            visited.add(current)


            for neighbor in parking_graph.get(
                current,
                []
            ):

                if neighbor not in visited:

                    queue.append(
                        (
                            neighbor,
                            path + [neighbor]
                        )
                    )


    return []