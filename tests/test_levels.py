import unittest

from game.levels import LEVELS, validate_levels


class LevelDataTests(unittest.TestCase):
    def test_levels_are_valid(self) -> None:
        validate_levels()

    def test_has_multiple_levels(self) -> None:
        self.assertGreaterEqual(len(LEVELS), 5)

    def test_star_scores_are_ascending(self) -> None:
        for level in LEVELS:
            self.assertLess(level.star_scores[0], level.star_scores[1])
            self.assertLess(level.star_scores[1], level.star_scores[2])


if __name__ == "__main__":
    unittest.main()

