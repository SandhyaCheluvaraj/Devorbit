import { useState } from "react"
import { Check, Clock3, Target } from "lucide-react"
import "@/styles/components/todays-goals.css"
const initialGoals = [
  {
    id: 1,
    title: "Complete one Python lesson",
    description: "Strengthen your Python fundamentals",
    duration: "20 min",
    completed: false,
  },
  {
    id: 2,
    title: "Solve 5 practice questions",
    description: "Put your knowledge into practice",
    duration: "15 min",
    completed: false,
  },
  {
    id: 3,
    title: "Work on a development project",
    description: "Make progress on something you've built",
    duration: "30 min",
    completed: false,
  },
]

function TodaysGoals() {
  const [goals, setGoals] = useState(initialGoals)

  const completedCount = goals.filter(
    (goal) => goal.completed
  ).length

  const progress = (completedCount / goals.length) * 100

  function toggleGoal(id: number) {
    setGoals((currentGoals) =>
      currentGoals.map((goal) =>
        goal.id === id
          ? { ...goal, completed: !goal.completed }
          : goal
      )
    )
  }

  return (
    <section className="todays-goals">
      <div className="todays-goals__heading">
        <div>
          <p className="todays-goals__eyebrow">
            STAY CONSISTENT
          </p>
          <h2>Today's goals</h2>
        </div>

        <div className="todays-goals__summary">
          <Target size={16} />
          <span>{completedCount}/{goals.length} completed</span>
        </div>
      </div>

      <div className="todays-goals__progress">
        <div style={{ width: `${progress}%` }} />
      </div>

      <div className="todays-goals__list">
        {goals.map((goal) => (
          <button
            key={goal.id}
            className={`todays-goals__item ${
              goal.completed ? "todays-goals__item--completed" : ""
            }`}
            onClick={() => toggleGoal(goal.id)}
          >
            <span className="todays-goals__check">
              {goal.completed && <Check size={15} />}
            </span>

            <span className="todays-goals__content">
              <span className="todays-goals__title">
                {goal.title}
              </span>

              <span className="todays-goals__description">
                {goal.description}
              </span>
            </span>

            <span className="todays-goals__duration">
              <Clock3 size={13} />
              {goal.duration}
            </span>
          </button>
        ))}
      </div>
    </section>
  )
}

export default TodaysGoals