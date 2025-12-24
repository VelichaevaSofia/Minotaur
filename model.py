from typing import List, Tuple, Dict

class Maze:

    def __init__(self, grid: List[List[str]], minotaur_pos: Tuple[int, int]):
        self.grid = grid
        self.rows = len(grid)
        self.cols = len(grid[0])
        self.minotaur_row, self.minotaur_col = minotaur_pos
        self._validate()

    def _validate(self):
        r, c = self.minotaur_row, self.minotaur_col
        if not (0 <= r < self.rows and 0 <= c < self.cols):
            raise ValueError("позиция Минотавра выходит за пределы поля")
        if self.grid[r][c] == '#':
            raise ValueError("минотавр не может стоять на стене")

    def is_wall(self, r: int, c: int) -> bool:
        return self.grid[r][c] == '#'

    def is_border(self, r: int, c: int) -> bool:
        return r == 0 or r == self.rows - 1 or c == 0 or c == self.cols - 1

    def get_neighbors(self, r: int, c: int) -> List[Tuple[int, int]]:
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        neighbors = []
        for dr, dc in directions:
            nr, nc = r + dr, c + dc
            if (0 <= nr < self.rows and 0 <= nc < self.cols and
                not self.is_wall(nr, nc)):
                neighbors.append((nr, nc))
        return neighbors


class FlowNetwork:

    def __init__(self, maze: Maze):
        self.maze = maze
        self.vertex_count = 0  # общее количество вершин в сети
        self.source = -1       # исток (откуда выходит поток)
        self.sink = -1         # сток (куда входит поток)
        self.graph = {}        # граф в виде словаря: вершина -> {сосед: пропускная_способность}
        self.vertex_mapping = {}  # отображение координат клетки на пару вершин (in, out)
        self._build_network()

    def _build_network(self):
       #создаём раздвоенные вершины для каждой свободной клетки
        for r in range(self.maze.rows):
            for c in range(self.maze.cols):
                if not self.maze.is_wall(r, c):
                    in_vertex = self.vertex_count
                    out_vertex = self.vertex_count + 1
                    self.vertex_count += 2
                    self.vertex_mapping[(r, c)] = (in_vertex, out_vertex)
                    # ребро между in и out с пропускной способностью 1
                    self.add_edge(in_vertex, out_vertex, 1)

        # создаём исток и сток
        self.source = self.vertex_count
        self.sink = self.vertex_count + 1
        self.vertex_count += 2

        # подключаем исток к Минотавру
        mino_in, mino_out = self.vertex_mapping[(self.maze.minotaur_row, self.maze.minotaur_col)]
        self.add_edge(self.source, mino_in, float('inf'))

        # подключаем все крайние клетки к стоку
        for (r, c), (in_v, out_v) in self.vertex_mapping.items():
            if self.maze.is_border(r, c):
                self.add_edge(out_v, self.sink, 1)

        # соединяем соседние свободные клетки
        for (r, c), (in_v, out_v) in self.vertex_mapping.items():
            for nr, nc in self.maze.get_neighbors(r, c):
                neighbor_in, neighbor_out = self.vertex_mapping[(nr, nc)]
                self.add_edge(out_v, neighbor_in, 1)

    def add_edge(self, u: int, v: int, capacity: float):
        if u not in self.graph:
            self.graph[u] = {}
        if v not in self.graph:
            self.graph[v] = {}
        self.graph[u][v] = self.graph[u].get(v, 0) + capacity
        if u not in self.graph[v]:
            self.graph[v][u] = 0

    def get_graph(self) -> Dict[int, Dict[int, float]]:
        return self.graph

    def get_source(self) -> int:
        return self.source

    def get_sink(self) -> int:
        return self.sink

    def get_vertex_count(self) -> int:
        return self.vertex_count