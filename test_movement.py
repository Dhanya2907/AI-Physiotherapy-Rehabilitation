import unittest
from movement_analysis import calculate_angle, normalize_exercise


class MovementTests(unittest.TestCase):
    def test_right_angle(self):
        self.assertAlmostEqual(calculate_angle((1, 0), (0, 0), (0, 1)), 90, places=3)

    def test_straight_angle(self):
        self.assertAlmostEqual(calculate_angle((-1, 0), (0, 0), (1, 0)), 180, delta=0.1)

    def test_exercise_name(self):
        self.assertEqual(normalize_exercise("sit-to-stand"), "SIT TO STAND")
