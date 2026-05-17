import unittest

from game.entities import build_level, create_bird, create_space
from game.levels import LEVELS


class PhysicsSmokeTests(unittest.TestCase):
    def test_world_can_step_first_level(self) -> None:
        space = create_space()
        objects = build_level(space, LEVELS[0])
        for _ in range(10):
            space.step(1 / 60)
        self.assertEqual(len(objects.targets), 1)
        self.assertGreater(len(objects.blocks), 0)

    def test_can_create_launched_bird(self) -> None:
        space = create_space()
        bird = create_bird(space, "dash", (180, 500), (800, -300))
        space.step(1 / 60)
        self.assertGreater(bird.body.position.x, 180)


if __name__ == "__main__":
    unittest.main()

