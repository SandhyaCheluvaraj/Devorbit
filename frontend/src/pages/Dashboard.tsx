import "@/styles/components/dashboard.css"

import ContinueLearning from "@/components/dashboard/ContinueLearning"
import TodaysGoals from "@/components/dashboard/TodaysGoals"

function Dashboard() {
  return (
    <div className="dashboard">
      <section className="dashboard__welcome">
        <div>
          <p className="dashboard__eyebrow">
            YOUR WORKSPACE
          </p>

          <h1>Welcome back.</h1>

          <p>
            Your space to learn, experiment, and build something meaningful.
          </p>
        </div>
      </section>

      <div className="dashboard__content-grid">
        <ContinueLearning />
        <TodaysGoals />
      </div>
    </div>
  )
}

export default Dashboard