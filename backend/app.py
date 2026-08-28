import threading

from flask import Flask, jsonify
from flask_cors import CORS

from pose_detector import get_workout_state, run_pose_detection, stop_pose_detection

app = Flask(__name__)
CORS(app)


@app.get("/")
def home():
    return jsonify(message="AI Fitness Coach backend is running")


@app.post("/api/workout/start")
def start_workout():
    if get_workout_state()["running"]:
        return jsonify(message="Workout is already running", state=get_workout_state()), 409

    threading.Thread(target=run_pose_detection, daemon=True).start()
    return jsonify(message="Workout started"), 202


@app.get("/api/workout/status")
def workout_status():
    return jsonify(get_workout_state())


@app.post("/api/workout/stop")
def stop_workout():
    stop_pose_detection()
    return jsonify(message="Stop requested")


if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
