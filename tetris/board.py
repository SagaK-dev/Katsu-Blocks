from settings import ROWS, COLS

class Board:
    def __init__(self):
        self.grid = [[None for _ in range(COLS)] for _ in range(ROWS)]

    def inside(self, x, y):
        return 0 <= x < COLS and y < ROWS

    def valid(self, tetromino, dx=0, dy=0, test_shape=None):
        shape = test_shape if test_shape is not None else tetromino.shape
        for y, row in enumerate(shape):
            for x, cell in enumerate(row):
                if not cell:
                    continue
                nx = tetromino.x + x + dx
                ny = tetromino.y + y + dy
                if nx < 0 or nx >= COLS or ny >= ROWS:
                    return False
                if ny >= 0 and self.grid[ny][nx]:
                    return False
        return True

    def lock(self, tetromino):
        """Place a fully visible, valid piece. Reject a top-out atomically."""
        cells = [(tetromino.x + x, tetromino.y + y)
                 for y, row in enumerate(tetromino.shape)
                 for x, cell in enumerate(row) if cell]
        if not self.valid(tetromino) or any(y < 0 for _, y in cells):
            return False
        for x, y in cells:
            self.grid[y][x] = tetromino.color
        return True

    def clear_lines(self):
        new_grid = [row for row in self.grid if any(cell is None for cell in row)]
        cleared = ROWS - len(new_grid)
        while len(new_grid) < ROWS:
            new_grid.insert(0, [None] * COLS)
        self.grid = new_grid
        return cleared

    def is_game_over(self):
        return any(cell is not None for cell in self.grid[0])

    def ghost_y(self, tetromino):
        y = tetromino.y
        while self.valid(tetromino, dy=(y - tetromino.y + 1)):
            y += 1
        return y
