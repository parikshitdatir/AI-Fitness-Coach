import threading

import cv2
import mediapipe as mp
import numpy as np

from exercise_counter import PushupCounter
from utils import calculate_angle

mp_drawing = mp.solutions.drawing_utils
mp_pose = mp.solutions.pose

_state_lock = threading.Lock()
_stop_event = threading.Event()
_counter = PushupCounter()
_state = {
    "running": False,
    "exercise": "pushup",
    "reps": 0,
    "stage": None,
    "arm_angle": None,
    "body_angle": None,
    "feedback": "Ready to start",
    "form_counts": {
        "good_form": 0,
        "slight_hip_bend": 0,
        "poor_form": 0,
        "rejected": 0,
    },
    "last_summary": None,
}


def get_workout_state():
    with _state_lock:
        return dict(_state)


def _set_state(**updates):
    with _state_lock:
        _state.update(updates)


def stop_pose_detection():
    _stop_event.set()


def run_pose_detection():
    if get_workout_state()["running"]:
        return

    _stop_event.clear()
    _counter.reset()
    _set_state(
        running=True,
        reps=0,
        stage=None,
        feedback="Starting camera...",
        form_counts={
            "good_form": 0,
            "slight_hip_bend": 0,
            "poor_form": 0,
            "rejected": 0,
        },
        last_summary=None,
    )

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        _set_state(running=False, feedback="Camera unavailable")
        return

    try:
        with mp_pose.Pose(min_detection_confidence=0.7, min_tracking_confidence=0.7) as pose:
            while cap.isOpened() and not _stop_event.is_set():
                success, frame = cap.read()
                if not success:
                    _set_state(feedback="Unable to read camera frame")
                    break

                image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                image.flags.writeable = False
                results = pose.process(image)
                image.flags.writeable = True
                image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

                if results.pose_landmarks:
                    landmarks = results.pose_landmarks.landmark
                    point = lambda landmark: [landmarks[landmark.value].x, landmarks[landmark.value].y]

                    shoulder = point(mp_pose.PoseLandmark.LEFT_SHOULDER)
                    elbow = point(mp_pose.PoseLandmark.LEFT_ELBOW)
                    wrist = point(mp_pose.PoseLandmark.LEFT_WRIST)
                    hip = point(mp_pose.PoseLandmark.LEFT_HIP)
                    ankle = point(mp_pose.PoseLandmark.LEFT_ANKLE)

                    arm_angle = calculate_angle(shoulder, elbow, wrist)
                    body_angle = calculate_angle(shoulder, hip, ankle)

                    # Use the shoulder/hip midpoint relative to the ankle as
                    # a normalized body-position feature. Because it is based
                    # on relative landmark coordinates, translating the camera
                    # up/down does not by itself create a fake push-up.
                    body_midpoint = [
                        (shoulder[0] + hip[0]) / 2.0,
                        (shoulder[1] + hip[1]) / 2.0,
                    ]
                    body_scale = float(np.linalg.norm(np.array(body_midpoint) - np.array(ankle)))
                    body_position = (body_midpoint[1] - ankle[1]) / max(body_scale, 1e-6)

                    snapshot = _counter.update(
                        arm_angle,
                        body_angle,
                        body_position=body_position,
                    )
                    _set_state(running=True, **snapshot)

                    height, width = image.shape[:2]
                    elbow_xy = tuple(np.multiply(elbow, [width, height]).astype(int))
                    cv2.putText(image, str(int(arm_angle)), elbow_xy,
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                else:
                    _set_state(feedback="Move fully into camera view")

                state = get_workout_state()
                cv2.rectangle(image, (0, 0), (390, 125), (0, 0, 0), -1)
                cv2.putText(image, "PUSH-UPS", (15, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                cv2.putText(image, str(state["reps"]), (15, 88), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 0), 3)
                cv2.putText(image, state["feedback"], (145, 75), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)

                if results.pose_landmarks:
                    mp_drawing.draw_landmarks(
                        image, results.pose_landmarks, mp_pose.POSE_CONNECTIONS,
                        mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=2),
                        mp_drawing.DrawingSpec(color=(255, 0, 0), thickness=2, circle_radius=2),
                    )

                cv2.imshow("AI Fitness Coach", image)
                if cv2.waitKey(10) & 0xFF == ord("q"):
                    break
    finally:
        cap.release()
        cv2.destroyAllWindows()
        _set_state(
            running=False,
            feedback="Workout stopped",
            last_summary=_counter.summary(),
            form_counts={
                "good_form": _counter.good_reps,
                "slight_hip_bend": _counter.slight_bend_reps,
                "poor_form": _counter.poor_form_reps,
                "rejected": _counter.rejected_reps,
            },
        )
        _stop_event.clear()
