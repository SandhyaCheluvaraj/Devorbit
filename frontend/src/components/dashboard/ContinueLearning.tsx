import { ArrowRight, BookOpen, Clock } from "lucide-react"
import "@/styles/components/continue-learning.css"
function ContinueLearning() {
  return (
    <section className="continue-learning">
      <div className="continue-learning__heading">
        <div>
          <p className="continue-learning__eyebrow">
            KEEP THE MOMENTUM
          </p>
          <h2>Continue learning</h2>
        </div>

        <button className="continue-learning__view-all">
          View all
          <ArrowRight size={16} />
        </button>
      </div>

      <div className="continue-learning__card">
        <div className="continue-learning__icon">
          <BookOpen size={24} />
        </div>

        <div className="continue-learning__content">
          <span className="continue-learning__category">
            PROGRAMMING
          </span>

          <h3>Python Development</h3>

          <p>
            Strengthen your Python foundations and build practical
            development skills.
          </p>

          <div className="continue-learning__meta">
            <span>
              <Clock size={14} />
              Learning path
            </span>
            <span>0% completed</span>
          </div>

          <div className="continue-learning__progress">
            <div />
          </div>
        </div>
      </div>
    </section>
  )
}

export default ContinueLearning