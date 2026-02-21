"""
Main Logic Rules:
1. Safe(x,y) ↔ ¬Hole(x,y) ∧ ¬Obstacle(x,y) ∧ InBounds(x,y)
2. CanMove(from, to) ↔ Adjacent(from, to) ∧ Safe(to)
3. ExploredSafe(x,y) ↔ Explored(x,y) ∧ Safe(x,y)
"""

from collections import deque


class MarsLogicEngine:
    def __init__(self, grid_size):
        self.grid_size = grid_size
        self.holes = set()
        self.obstacles = set()
        self.resources = set()
        self.explored = set()
        self.robot_pos = (0, 0)

    def add_hole(self, x, y):
        self.holes.add((x, y))

    def add_obstacle(self, x, y):
        self.obstacles.add((x, y))

    def add_resource(self, x, y):
        self.resources.add((x, y))

    def mark_explored(self, x, y):
        self.explored.add((x, y))

    def is_safe(self, x, y):
        """Logic Rule 1: Safe(x,y) ↔ ¬Hole(x,y) ∧ ¬Obstacle(x,y) ∧ InBounds(x,y)"""
        if not self.in_bounds(x, y):
            return False
        if (x, y) in self.holes:
            return False
        if (x, y) in self.obstacles:
            return False
        return True

    def in_bounds(self, x, y):
        return 0 <= x < self.grid_size and 0 <= y < self.grid_size

    def is_explored_and_safe(self, x, y):
        """Logic Rule 2: ExploredSafe(x,y) ↔ Explored(x,y) ∧ Safe(x,y)"""
        return (x, y) in self.explored and self.is_safe(x, y)

    def can_move(self, from_pos, to_pos):
        """Logic Rule 3: CanMove(from, to) ↔ Adjacent(from, to) ∧ Safe(to)"""
        fx, fy = from_pos
        tx, ty = to_pos

        if abs(fx - tx) + abs(fy - ty) != 1:
            return False

        return self.is_safe(tx, ty)

    def get_valid_moves(self, pos):
        """Get all valid moves from current position"""
        x, y = pos
        moves = []
        directions = [(0, -1), (0, 1), (-1, 0), (1, 0)]

        for dx, dy in directions:
            new_x, new_y = x + dx, y + dy
            if self.can_move(pos, (new_x, new_y)):
                moves.append((new_x, new_y))

        return moves

    def find_path_to_resource(self, start):
        """BFS algorithm to find shortest path to nearest resource"""
        if not self.resources:
            return []

        queue = deque([(start, [start])])
        visited = {start}

        while queue:
            current, path = queue.popleft()

            if current in self.resources:
                return path

            for next_pos in self.get_valid_moves(current):
                if next_pos not in visited:
                    visited.add(next_pos)
                    queue.append((next_pos, path + [next_pos]))

        valid_moves = self.get_valid_moves(start)
        if valid_moves:
            return [start, valid_moves[0]]

        return []

    def collect_resource(self, x, y):
        """Collect resource at position"""
        if (x, y) in self.resources:
            self.resources.remove((x, y))
            return True
        return False
