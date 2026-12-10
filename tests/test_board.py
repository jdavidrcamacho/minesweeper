"""Regression checks for the game rules."""

import unittest
from unittest.mock import patch

from src.mines import Board


class BoardTests(unittest.TestCase):
    """Cover input validation and both ways a game ends."""

    def test_invalid_settings(self) -> None:
        for settings in (
            (0, 9, 0),
            (9, -1, 0),
            (25, 9, 0),
            (9, 31, 0),
            (9, 9, -1),
            (2, 2, 4),
        ):
            with self.subTest(settings=settings), self.assertRaises(ValueError):
                Board(*settings)

    def test_first_click_is_safe_even_with_one_safe_cell(self) -> None:
        board = Board(2, 3, 5)
        board.reveal((1, 2))
        self.assertEqual(board.mines, set(board.cells()) - {(1, 2)})
        self.assertEqual(board.revealed, {(1, 2): 3})
        self.assertTrue(board.won)

    def test_empty_region_reveals_border_but_respects_flags(self) -> None:
        board = Board(3, 3, 1)
        board.toggle_flag((0, 1))
        board.reveal((0, 1))
        self.assertIsNone(board.mines)

        with patch("src.mines.random.sample", return_value=[(2, 2)]):
            board.reveal((0, 0))
        self.assertEqual(len(board.revealed), 5)
        self.assertEqual(board.revealed[(1, 1)], 1)
        self.assertNotIn((0, 1), board.revealed)
        self.assertFalse(board.won)

        board.toggle_flag((0, 1))
        board.reveal((0, 1))
        self.assertTrue(board.won)
        board.reveal((2, 2))
        self.assertIsNone(board.hit)

    def test_losing_freezes_only_the_current_game(self) -> None:
        board = Board(2, 2, 1)
        with patch("src.mines.random.sample", return_value=[(1, 1)]):
            board.reveal((0, 0))
        board.reveal((1, 1))
        board.reveal((0, 1))
        board.toggle_flag((1, 0))
        self.assertEqual(board.hit, (1, 1))
        self.assertEqual(board.revealed, {(0, 0): 1})
        self.assertEqual(board.flags, set())

        fresh = Board(1, 1, 0)
        fresh.reveal((0, 0))
        self.assertTrue(fresh.won)
