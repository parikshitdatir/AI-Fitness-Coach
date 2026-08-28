import unittest

from exercise_counter import PushupCounter


class PushupCounterTests(unittest.TestCase):
    def setUp(self):
        self.counter = PushupCounter(cooldown=0)

    def complete_rep(self, body_angle, t=2):
        self.counter.update(170, body_angle, body_position=0.0, now=t - 1)
        return self.counter.update(60, body_angle, body_position=0.10, now=t)

    def test_good_rep(self):
        self.complete_rep(160)
        self.assertEqual(self.counter.counter, 1)
        self.assertEqual(self.counter.good_reps, 1)

    def test_slight_hip_bend_counts(self):
        self.complete_rep(138)
        self.assertEqual(self.counter.counter, 1)
        self.assertEqual(self.counter.slight_bend_reps, 1)

    def test_poor_form_counts_with_warning(self):
        self.complete_rep(125)
        self.assertEqual(self.counter.counter, 1)
        self.assertEqual(self.counter.poor_form_reps, 1)

    def test_severe_bend_is_rejected(self):
        self.complete_rep(110)
        self.assertEqual(self.counter.counter, 0)
        self.assertEqual(self.counter.rejected_reps, 1)

    def test_arm_movement_without_body_movement_is_not_a_rep(self):
        self.counter.update(170, 160, body_position=0.0, now=1)
        self.counter.update(60, 160, body_position=0.03, now=2)
        self.assertEqual(self.counter.counter, 0)

    def test_camera_translation_does_not_create_a_rep(self):
        self.counter.update(170, 160, body_position=0.0, now=1)
        self.counter.update(60, 160, body_position=0.03, now=2)
        self.assertEqual(self.counter.counter, 0)


if __name__ == "__main__":
    unittest.main()
