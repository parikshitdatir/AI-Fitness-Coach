<div align="center">

# 🏋️ AI Fitness Coach
### Real-Time Computer Vision for Exercise Tracking & Form Feedback

**A webcam-based fitness assistant that combines MediaPipe pose estimation with geometric movement analysis to count push-ups and provide immediate form feedback.**

![Python](https://img.shields.io/badge/Python-3.x-blue?logo=python&logoColor=white)
![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)
![Flask](https://img.shields.io/badge/Flask-REST_API-black?logo=flask)
![OpenCV](https://img.shields.io/badge/OpenCV-Computer_Vision-5C3EE8?logo=opencv&logoColor=white)
![MediaPipe](https://img.shields.io/badge/MediaPipe-Pose-00A67E)
![Status](https://img.shields.io/badge/status-active_development-61e596)
![License](https://img.shields.io/badge/license-MIT-green)

</div>

> [!NOTE]
> The current working exercise is **push-up tracking**. Squat detection and vertical-jump analysis are roadmap items, not completed features.

## 🚀 Overview

AI Fitness Coach explores a simple question: **can a standard webcam become a useful workout-tracking interface without specialized wearable hardware?** The application captures live video, estimates human pose landmarks with MediaPipe, converts selected landmarks into joint angles, and applies a deterministic state machine to identify valid push-up repetitions.

The project deliberately separates two kinds of intelligence: **MediaPipe provides pretrained AI-based pose estimation**, while the exercise logic uses transparent geometric rules. This makes the current prototype easy to understand, debug, and extend.

## ✨ Current Features

- Real-time webcam capture with OpenCV
- Human pose estimation with MediaPipe Pose
- Left-side shoulder, elbow, wrist, hip, and ankle landmark extraction
- Elbow-angle and body-alignment calculation
- State-machine based push-up repetition counting
- Basic posture validation before a repetition is accepted
- Live feedback: `Ready`, `Good Rep`, `Keep Body Straight`, and camera-position guidance
- Pose skeleton and joint-angle visualization
- Flask API for start, stop, and workout status
- React/Vite dashboard that polls live workout statistics
- Unit tests for angle calculation and rep-counting logic

## 🧠 How It Works

```text
Webcam
  │
  ▼
OpenCV frame capture
  │
  ▼
MediaPipe Pose
  │
  ▼
Body landmarks
  │
  ├── Shoulder ─ Elbow ─ Wrist  → elbow angle
  └── Shoulder ─ Hip ─ Ankle    → body alignment angle
  │
  ▼
Push-up state machine
  │
  ├── arm > 160° + straight body → UP / Ready
  └── arm < 70° + prior UP        → valid DOWN transition
  │
  ▼
Rep count + real-time feedback
  │
  ▼
Flask status API → React dashboard
```

### Joint-angle calculation

For three 2D landmarks `A`, `B`, and `C`, the angle at `B` is derived from the difference between two `atan2` directions and normalized to `0–180°`.

```text
θ = | atan2(Cy - By, Cx - Bx) - atan2(Ay - By, Ax - Bx) |
```

The current push-up detector evaluates:

- **Arm angle:** shoulder → elbow → wrist
- **Body angle:** shoulder → hip → ankle

### Push-up state machine

A rep is not counted merely because the elbow is bent. The system first needs a valid upper position, then a valid lower transition while posture remains acceptable.

```text
START
  │
  ├─ Body angle ≤ 150° ─────────────→ "Keep Body Straight"
  │
  └─ Body angle > 150°
           │
           ├─ Arm angle > 160° ─────→ stage = UP / "Ready"
           │
           └─ Arm angle < 70°
                  + previous stage = UP
                  + cooldown elapsed
                           │
                           ▼
                    reps += 1
                    stage = DOWN
                    "Good Rep"
```

A one-second cooldown also guards against accidental rapid duplicate counts.

## 🏗️ System Architecture

```text
┌─────────────────────────────┐
│       React + Vite UI       │
│ reps • angles • feedback    │
└──────────────┬──────────────┘
               │ HTTP
               ▼
┌─────────────────────────────┐
│          Flask API          │
│ start • status • stop       │
└──────────────┬──────────────┘
               │ background worker
               ▼
┌─────────────────────────────┐
│       OpenCV + Webcam       │
└──────────────┬──────────────┘
               ▼
┌─────────────────────────────┐
│       MediaPipe Pose        │
└──────────────┬──────────────┘
               ▼
┌─────────────────────────────┐
│ Geometry + PushupCounter    │
│ angles • posture • state    │
└─────────────────────────────┘
```

## 🛠️ Tech Stack

| Technology | Role |
|---|---|
| Python | Computer-vision and exercise-analysis backend |
| Flask | HTTP API |
| Flask-CORS | Local frontend/backend communication |
| OpenCV | Webcam capture, drawing, and live visualization |
| MediaPipe Pose | Pretrained human-pose landmark estimation |
| NumPy | Geometric calculations |
| React 18 | User interface |
| Vite 5 | Frontend development and build tooling |

## 📁 Project Structure

```text
ai-fitness-coach/
├── backend/
│   ├── app.py                 # Flask API
│   ├── pose_detector.py       # Camera + MediaPipe processing loop
│   ├── exercise_counter.py    # Push-up state machine
│   ├── utils.py               # Shared angle calculation
│   ├── requirements.txt
│   └── tests/
│       └── test_exercise_counter.py
├── frontend/
│   ├── src/
│   │   ├── App.jsx            # Live workout dashboard
│   │   ├── App.css
│   │   └── main.jsx
│   ├── index.html
│   ├── package.json
│   ├── package-lock.json
│   └── vite.config.js
├── docs/
│   └── screenshots/           # Add demo images here
├── .gitignore
├── CONTRIBUTING.md
├── LICENSE
└── README.md
```

## ⚙️ Installation

### Prerequisites

- Python 3
- Node.js + npm
- A working webcam
- A desktop environment capable of displaying an OpenCV window

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/AI-Fitness-Coach.git
cd AI-Fitness-Coach
```

### 2. Backend setup

```bash
cd backend
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

macOS/Linux:

```bash
source venv/bin/activate
```

Install dependencies and run the API:

```bash
pip install -r requirements.txt
python app.py
```

The backend runs at `http://127.0.0.1:5000` by default.

### 3. Frontend setup

Open a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the local URL printed by Vite.

## ▶️ Usage

1. Start the Flask backend.
2. Start the React frontend.
3. Open the Vite development URL in your browser.
4. Click **Start Push-up Workout**.
5. Position your full body so the **left side** is clearly visible to the webcam.
6. Perform push-ups. The OpenCV window displays pose landmarks, rep count, and feedback while the React dashboard polls the same workout state.
7. Click **Stop** in the dashboard or press `Q` while the OpenCV window is focused.

> Camera position, lighting, occlusion, and exercise technique affect the quality of pose estimation.

## 🔌 API Reference

### `GET /`
Backend health message.

### `POST /api/workout/start`
Starts the camera/pose-processing worker. Returns `202` when a new workout starts and `409` if one is already active.

### `GET /api/workout/status`
Returns the latest workout state.

```json
{
  "running": true,
  "exercise": "pushup",
  "reps": 4,
  "stage": "down",
  "arm_angle": 63.2,
  "body_angle": 166.8,
  "feedback": "Good Rep"
}
```

### `POST /api/workout/stop`
Requests a graceful stop of the current workout.

## 🧪 Tests

The repository includes lightweight unit tests for deterministic logic that can be tested without a camera.

```bash
cd backend
python -m unittest discover -s tests
```

Current tests cover angle geometry, valid push-up transitions, and rejection of a rep when body posture fails the configured threshold.

## 🎥 Demo & Screenshots

Add real project media to `docs/screenshots/` and replace this section with images/GIFs. Recommended captures:

1. React dashboard before a workout
2. OpenCV pose skeleton during the upper push-up position
3. A successful repetition showing `Good Rep`
4. Incorrect alignment showing `Keep Body Straight`
5. A 15–25 second GIF showing the complete flow

**Do not use mock screenshots as evidence of functionality.** A short real demo is much stronger.

## ⚠️ Current Limitations

- Push-ups are the only fully implemented exercise.
- The detector currently uses the left side of the body; camera angle matters.
- Exercise classification uses manually selected geometric thresholds rather than a learned classifier.
- The browser dashboard receives statistics by polling; the annotated video remains in a local OpenCV window.
- There is no database, authentication, workout history, or cloud deployment yet.
- No formal labeled evaluation dataset has been created, so the project intentionally makes **no unsupported accuracy percentage claim**.
- Thresholds may require tuning for different body positions, camera perspectives, and movement styles.

## 📊 Evaluation Plan

A future reproducible evaluation should record labeled repetitions across multiple people, camera distances, lighting conditions, and execution qualities. Useful metrics include rep-count error, precision/recall for valid-rep detection, false positives, false negatives, and form-feedback agreement with manually labeled examples.

## 🗺️ Roadmap

### Phase 1 — Core prototype
- [x] Webcam capture
- [x] MediaPipe pose estimation
- [x] Joint-angle analysis
- [x] Push-up state machine
- [x] Basic posture feedback
- [x] Flask workout API
- [x] React live-stat dashboard
- [x] Basic deterministic unit tests

### Phase 2 — Exercise engine
- [ ] Squat detection and form analysis
- [ ] Bicep-curl detection
- [ ] Lunge detection
- [ ] Plank analysis
- [ ] Exercise selection in the UI
- [ ] Exercise-specific configurable thresholds

### Phase 3 — Better real-time experience
- [ ] Browser-native camera/annotated video experience
- [ ] WebSocket or Server-Sent Events updates
- [ ] Range-of-motion scoring
- [ ] Rep tempo analysis
- [ ] Rep-quality score
- [ ] Workout summaries and history

### Phase 4 — Sports & ML research
- [ ] Vertical-jump analysis
- [ ] Takeoff/landing mechanics
- [ ] Adaptive thresholds
- [ ] Learned exercise classification
- [ ] Multi-person / multi-angle experiments

## 💡 Engineering Decisions

**Why MediaPipe?** It supplies real-time pretrained pose landmarks without requiring a custom pose model to be trained from scratch.

**Why geometric rules?** Push-up phases have interpretable joint configurations. Angle thresholds make the first prototype transparent and easy to debug.

**Why a state machine?** A threshold can remain true for many consecutive frames. Tracking the `UP → DOWN` transition prevents one physical repetition from being counted once per frame.

**Why Flask + React?** The separation keeps computer-vision processing in Python while allowing the interface to evolve independently as a web application.

## 🔒 Privacy

The current prototype processes webcam frames locally through OpenCV/MediaPipe and does not intentionally upload or persist workout video. If cloud storage, accounts, or remote inference are added later, the privacy model should be revisited and documented.

## 🤝 Contributing

Issues, ideas, and pull requests are welcome. See `CONTRIBUTING.md` for the suggested workflow.

## 📄 License

This project is released under the **MIT License**. See `LICENSE` for details.

## 👨‍💻 Author

**Parikshit Datir**  
B.Tech — Industrial IoT

Interests: Artificial Intelligence · Computer Vision · IoT · Automation · Sports Technology · Full-Stack Development

---

<div align="center">
Built as a hands-on exploration of real-time pose estimation, movement geometry, and human-centered fitness technology.
</div>


## Rep Quality Classification

Every completed push-up is graded using the lowest body angle observed during the repetition:

| Body angle | Result |
| --- | --- |
| **145–180°** | 🟢 Good form — counted |
| **130–145°** | 🟡 Slight hip bend — counted |
| **120–130°** | 🟠 Poor form — counted with warning |
| **<120°** | 🔴 Too much bending — not counted |

At the end of a set, the application displays the total valid repetitions plus the number of repetitions in each form category and the number of rejected attempts.

The form grade is deliberately separated from movement detection: a real push-up with a small amount of hip bend is still counted rather than silently discarded.
