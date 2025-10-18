import math
from collections import deque


class BreadthFirstSearch:
    def __init__(self, start, goal, obstacles, grid_size=101, resolution=0.1):
        self.start = start
        self.goal = goal
        self.grid_size = grid_size
        self.inflation_radius = 0.2
        self.resolution = resolution
        self.grid = [[0 for _ in range(grid_size)] for _ in range(grid_size)]
        self.visited = [[False for _ in range(grid_size)] for _ in range(grid_size)]
        self.path = []

        # Mark obstacles on the grid
        for point in obstacles:
            x, y = self.coord_to_grid(point)
            if 0 <= x < grid_size and 0 <= y < grid_size:
                self.grid[x][y] = 1

        if self.grid[50][0] == 1:
            self.grid[50][0] = 0

    def coord_to_grid(self, coord):
        """ Convert (x, y) coordinates to grid indices """
        return int(round(coord[0] / self.resolution)), int(round(coord[1] / self.resolution))

    def is_valid(self, x, y):
        """ Check if the cell (x, y) is valid (within bounds and not an obstacle) """
        return 0 <= x < self.grid_size and 0 <= y < self.grid_size and self.grid[x][y] == 0 and not self.visited[x][y]

    def bfs(self, start_x, start_y):
        """ Perform BFS from the cell (start_x, start_y) """
        queue = deque([(start_x, start_y)])
        parent = {(start_x, start_y): None}
        self.visited[start_x][start_y] = True

        while queue:
            x, y = queue.popleft()

            # If the goal is reached, construct the path
            if (x, y) == self.coord_to_grid(self.goal):
                path = []
                while (x, y) != (start_x, start_y):
                    path.append((x, y))
                    x, y = parent[(x, y)]
                path.append((start_x, start_y))
                path.reverse()
                return [self.grid_to_coord(point) for point in path]

            # Explore neighbors (up, down, left, right)
            for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
                nx, ny = x + dx, y + dy
                if self.is_valid(nx, ny):
                    queue.append((nx, ny))
                    self.visited[nx][ny] = True
                    parent[(nx, ny)] = (x, y)

        # If no path is found
        return []

    def find_path(self):
        """ Find path from start to goal using BFS """
        start_x, start_y = self.coord_to_grid(self.start)
        return self.bfs(start_x, start_y)

    def grid_to_coord(self, grid_point):
        """ Convert grid indices back to (x, y) coordinates """
        return grid_point[0] * self.resolution, grid_point[1] * self.resolution

    def print_grid(self):
        for i in range(self.grid_size):
            for j in range(self.grid_size):
                if self.grid[i][j] == 1:
                    print(f"Obstacle at grid ({i}, {j})")

    def security_R(self):
        security_R = set()  # 使用集合避免重复
        inflation_steps = int(self.inflation_radius / self.resolution)

        # 遍历所有格子，查找原始障碍物并膨胀
        for x in range(self.grid_size):
            for y in range(self.grid_size):
                if self.grid[x][y] == 1:
                    for i in range(-inflation_steps, inflation_steps + 1):
                        for j in range(-inflation_steps, inflation_steps + 1):
                            nx, ny = x + i, y + j
                            if 0 <= nx < self.grid_size and 0 <= ny < self.grid_size:
                                if math.sqrt(i ** 2 + j ** 2) * self.resolution <= self.inflation_radius:
                                    if self.grid[nx][ny] == 0:
                                        security_R.add((nx, ny))

        # 更新网格并转换回坐标
        security_R_coord = []
        for point in security_R:
            self.grid[point[0]][point[1]] = 1  # 更新网格,将安全半径加入障碍物地图中
            security_R_coord.append(self.grid_to_coord(point))

        return security_R_coord
