import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tetris"))
from board import Board
from tetromino import Tetromino

class BoardTests(unittest.TestCase):
    def test_top_out_never_discards_a_piece(self):
        board = Board()
        piece = Tetromino("O")
        piece.y = -1
        old = [row[:] for row in board.grid]
        self.assertFalse(board.lock(piece))
        self.assertEqual(board.grid, old)

    def test_lock_valid_piece(self):
        board = Board()
        piece = Tetromino("O")
        piece.y = 0
        self.assertTrue(board.lock(piece))
        self.assertEqual(sum(cell is not None for row in board.grid for cell in row), 4)

    def test_collision_does_not_overwrite_occupied_cell(self):
        board = Board()
        piece = Tetromino("O")
        piece.y = 0
        board.grid[0][piece.x] = (1, 2, 3)
        old = [row[:] for row in board.grid]
        self.assertFalse(board.lock(piece))
        self.assertEqual(board.grid, old)

if __name__ == "__main__":
    unittest.main()
