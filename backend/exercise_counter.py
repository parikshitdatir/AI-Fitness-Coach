import time


class PushupCounter:
    """State-machine push-up counter with movement validation and form grading.

    Repetitions are accepted when the arms complete an UP -> DOWN transition
    and the normalized body position moves by a meaningful amount.

    Form is graded from the lowest body angle observed during the repetition:
      145-180° : good form
      130-145° : slight hip bend
      120-130° : poor form (counted with warning)
      <120°    : too much bending (not counted)
    """

    def __init__(
        self,
        up_threshold=160,
        down_threshold=70,
        cooldown=1.0,
        min_body_drop=0.075,
    ):
        self.up_threshold = up_threshold
        self.down_threshold = down_threshold
        self.cooldown = cooldown
        self.min_body_drop = min_body_drop
        self.reset()

    def reset(self):
        self.counter = 0
        self.stage = None
        self.last_rep_time = 0.0
        self.feedback = "Fix Position"
        self._up_body_position = None
        self._min_body_angle = None
        self.good_reps = 0
        self.slight_bend_reps = 0
        self.poor_form_reps = 0
        self.rejected_reps = 0

    @staticmethod
    def classify_form(body_angle):
        if body_angle >= 145:
            return "good"
        if body_angle >= 130:
            return "slight_bend"
        if body_angle >= 120:
            return "poor_form"
        return "rejected"

    def _form_feedback(self, category):
        return {
            "good": "Good Rep",
            "slight_bend": "Slight Hip Bend - Rep Counted",
            "poor_form": "Poor Form - Rep Counted",
            "rejected": "Too Much Hip Bend - Rep Not Counted",
        }[category]

    def update(self, arm_angle, body_angle, body_position=None, now=None):
        now = time.time() if now is None else now

        # While moving down, remember the worst body angle reached during
        # this repetition. This makes form grading representative of the
        # whole movement instead of one noisy video frame.
        if self.stage == "up":
            if self._min_body_angle is None:
                self._min_body_angle = float(body_angle)
            else:
                self._min_body_angle = min(self._min_body_angle, float(body_angle))

        if arm_angle > self.up_threshold:
            self.stage = "up"
            if body_position is not None:
                self._up_body_position = float(body_position)
            self._min_body_angle = float(body_angle)
            self.feedback = "Ready"

        elif arm_angle < self.down_threshold and self.stage == "up":
            if body_position is None or self._up_body_position is None:
                self.feedback = "Move Fully Into View"
                return self.snapshot(arm_angle, body_angle, body_position)

            body_drop = float(body_position) - self._up_body_position
            enough_body_movement = body_drop >= self.min_body_drop

            if not enough_body_movement:
                self.feedback = "Move Your Whole Body Down"
                return self.snapshot(arm_angle, body_angle, body_position)

            if now - self.last_rep_time > self.cooldown:
                completed_body_angle = min(
                    float(body_angle),
                    float(self._min_body_angle if self._min_body_angle is not None else body_angle),
                )
                category = self.classify_form(completed_body_angle)

                self.stage = "down"
                self.last_rep_time = now

                if category == "good":
                    self.counter += 1
                    self.good_reps += 1
                elif category == "slight_bend":
                    self.counter += 1
                    self.slight_bend_reps += 1
                elif category == "poor_form":
                    self.counter += 1
                    self.poor_form_reps += 1
                else:
                    self.rejected_reps += 1

                self.feedback = self._form_feedback(category)

        return self.snapshot(arm_angle, body_angle, body_position)

    def summary(self):
        return {
            "total_reps": self.counter,
            "good_form": self.good_reps,
            "slight_hip_bend": self.slight_bend_reps,
            "poor_form": self.poor_form_reps,
            "rejected": self.rejected_reps,
        }

    def snapshot(self, arm_angle=None, body_angle=None, body_position=None):
        return {
            "exercise": "pushup",
            "reps": self.counter,
            "stage": self.stage,
            "arm_angle": None if arm_angle is None else round(float(arm_angle), 1),
            "body_angle": None if body_angle is None else round(float(body_angle), 1),
            "body_position": None if body_position is None else round(float(body_position), 4),
            "feedback": self.feedback,
            "form_counts": {
                "good_form": self.good_reps,
                "slight_hip_bend": self.slight_bend_reps,
                "poor_form": self.poor_form_reps,
                "rejected": self.rejected_reps,
            },
        }
