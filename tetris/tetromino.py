import random
from settings import COLORS, COLS

SHAPES = {
    'I': [[0,0,0,0],
          [1,1,1,1],
          [0,0,0,0],
          [0,0,0,0]],
    'J': [[1,0,0],
          [1,1,1],
          [0,0,0]],
    'L': [[0,0,1],
          [1,1,1],
          [0,0,0]],
    'O': [[1,1],
          [1,1]],
    'S': [[0,1,1],
          [1,1,0],
          [0,0,0]],
    'T': [[0,1,0],
          [1,1,1],
          [0,0,0]],
    'Z': [[1,1,0],
          [0,1,1],
          [0,0,0]],
}

def rotate_matrix(shape):
    return [list(row) for row in zip(*shape[::-1])]

class BagGenerator:
    def __init__(self):
        self.bag = []
        self.refill()

    def refill(self):
        self.bag = list(SHAPES.keys())
        random.shuffle(self.bag)

    def next_piece_type(self):
        if not self.bag:
            self.refill()
        return self.bag.pop()

class Tetromino:
    def __init__(self, type_):
        self.type = type_
        self.shape = [row[:] for row in SHAPES[type_]]
        self.color = COLORS[type_]
        self.x = COLS // 2 - len(self.shape[0]) // 2
        self.y = -2
        self.remaining_rotations = 24  # 適当な上限

    def rotate(self):
        self.shape = rotate_matrix(self.shape)
