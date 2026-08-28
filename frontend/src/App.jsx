import { useEffect, useState } from 'react'
import './App.css'

const API = 'http://127.0.0.1:5000'

const emptyCounts = {
  good_form: 0,
  slight_hip_bend: 0,
  poor_form: 0,
  rejected: 0,
}

function App() {
  const [state, setState] = useState({
    running: false,
    reps: 0,
    feedback: 'Ready to start',
    arm_angle: null,
    body_angle: null,
    form_counts: emptyCounts,
    last_summary: null,
  })
  const [message, setMessage] = useState('')

  const request = async (path) => {
    try {
      const response = await fetch(`${API}${path}`, { method: 'POST' })
      const data = await response.json()
      setMessage(data.message || '')
    } catch {
      setMessage('Could not reach the Flask backend. Start it first.')
    }
  }

  useEffect(() => {
    const poll = async () => {
      try {
        const response = await fetch(`${API}/api/workout/status`)
        if (response.ok) setState(await response.json())
      } catch {
        // Backend may not be running yet.
      }
    }

    poll()
    const id = setInterval(poll, 500)
    return () => clearInterval(id)
  }, [])

  const counts = state.form_counts || emptyCounts
  const summary = state.last_summary

  return (
    <main className="shell">
      <nav>
        <strong>AI Fitness Coach</strong>
        <span>Computer Vision Workout Assistant</span>
      </nav>

      <section className="hero">
        <p className="eyebrow">MEDIAPIPE · OPENCV · REACT · FLASK</p>
        <h1>Train with real-time<br />pose intelligence.</h1>
        <p className="lede">
          A webcam-based fitness assistant that tracks push-ups, validates
          movement, grades body alignment, and gives immediate coaching feedback.
        </p>

        <div className="actions">
          <button onClick={() => request('/api/workout/start')} disabled={state.running}>
            Start Push-up Workout
          </button>
          <button className="secondary" onClick={() => request('/api/workout/stop')} disabled={!state.running}>
            End Set
          </button>
        </div>

        {message && <p className="message">{message}</p>}
      </section>

      <section className="stats">
        <article><span>REPS</span><strong>{state.reps ?? 0}</strong></article>
        <article><span>STATUS</span><strong className="small">{state.running ? 'Tracking' : 'Idle'}</strong></article>
        <article><span>ARM ANGLE</span><strong className="small">{state.arm_angle == null ? '—' : `${state.arm_angle}°`}</strong></article>
        <article><span>BODY ANGLE</span><strong className="small">{state.body_angle == null ? '—' : `${state.body_angle}°`}</strong></article>
      </section>

      <section className="feedback">
        <span>LIVE COACH</span>
        <h2>{state.feedback || 'Ready to start'}</h2>
      </section>

      <section className="form-guide">
        <div className="section-heading">
          <p className="eyebrow">REP QUALITY</p>
          <h2>Every repetition gets a form category.</h2>
          <p>Valid push-ups are counted even with a small amount of hip bend. Only severe bending below 120° is rejected.</p>
        </div>

        <div className="form-grid">
          <article className="good"><b>145–180°</b><strong>🟢 Good form</strong><span>{counts.good_form} reps</span></article>
          <article className="okay"><b>130–145°</b><strong>🟡 Slight hip bend</strong><span>{counts.slight_hip_bend} reps</span></article>
          <article className="poor"><b>120–130°</b><strong>🟠 Poor form</strong><span>{counts.poor_form} reps</span></article>
          <article className="reject"><b>&lt;120°</b><strong>🔴 Too much bending</strong><span>{counts.rejected} rejected</span></article>
        </div>
      </section>

      {!state.running && summary && summary.total_reps > 0 && (
        <section className="summary">
          <div className="section-heading">
            <p className="eyebrow">SET COMPLETE</p>
            <h2>Your push-up set</h2>
            <p>Here is the breakdown of every detected repetition by body-angle quality.</p>
          </div>

          <div className="summary-total">
            <span>TOTAL VALID REPS</span>
            <strong>{summary.total_reps}</strong>
          </div>

          <div className="summary-grid">
            <article><strong>{summary.good_form}</strong><span>Good form</span></article>
            <article><strong>{summary.slight_hip_bend}</strong><span>Slight hip bend</span></article>
            <article><strong>{summary.poor_form}</strong><span>Poor form</span></article>
            <article><strong>{summary.rejected}</strong><span>Rejected</span></article>
          </div>
        </section>
      )}

      <section className="features">
        <article><span>01</span><h3>Pose Estimation</h3><p>MediaPipe extracts body landmarks from each webcam frame in real time.</p></article>
        <article><span>02</span><h3>Geometric Analysis</h3><p>Shoulder, elbow, wrist, hip, and ankle landmarks are converted into joint angles.</p></article>
        <article><span>03</span><h3>Rep Intelligence</h3><p>A state machine validates movement transitions while a form engine grades the completed repetition.</p></article>
      </section>

      <section className="roadmap">
        <h2>Exercise roadmap</h2>
        <div><b>Push-ups</b><em>Available</em></div>
        <div><b>Squats</b><em>Planned</em></div>
        <div><b>Vertical Jump Analysis</b><em>Planned</em></div>
      </section>
    </main>
  )
}

export default App
