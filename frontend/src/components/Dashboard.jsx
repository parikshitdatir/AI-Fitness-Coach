import axios from 'axios'
import ExerciseCard from './ExerciseCard'

function Dashboard() {

  const startWorkout = async () => {
    await axios.get('http://127.0.0.1:5000/start-workout')
  }

  return (
    <div className="dashboard">

      <button onClick={startWorkout}>
        Start Workout
      </button>

      <br /><br />

      <div className="card-container">

        <ExerciseCard
          title="Pushups"
          description="AI-based pushup detection and counting"
        />

        <ExerciseCard
          title="Squats"
          description="Real-time squat form analysis"
        />

        <ExerciseCard
          title="Jump Analysis"
          description="Basketball vertical jump tracking"
        />

      </div>
    </div>
  )
}

export default Dashboard