import importlib.util
import os
import runpy
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

TETRIS_DIR = Path(__file__).resolve().parents[1] / "tetris"
sys.path.insert(0, str(TETRIS_DIR))


@unittest.skipUnless(importlib.util.find_spec("pygame"), "pygame not installed")
class GameSmokeTests(unittest.TestCase):
    def test_entry_point_hard_drop_hold_and_quit(self):
        with patch.dict(os.environ, {"SDL_VIDEODRIVER": "dummy",
                                     "SDL_AUDIODRIVER": "dummy",
                                     "PYGAME_HIDE_SUPPORT_PROMPT": "1"}):
            import pygame
            events = [
                [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE),
                 pygame.event.Event(pygame.KEYDOWN, key=pygame.K_c)],
                [pygame.event.Event(pygame.QUIT)],
            ]
            with patch.object(pygame.event, "get", side_effect=events):
                state = runpy.run_path(str(TETRIS_DIR / "main.py"), run_name="__main__")
        self.assertFalse(state["running"])
        self.assertEqual(sum(c is not None for row in state["board"].grid for c in row), 4)
        self.assertIsNotNone(state["hold_piece"])
