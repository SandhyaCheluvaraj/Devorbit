
import {
  Search,
  Bell,
  ChevronDown,
  Command,
} from "lucide-react"

import "@/styles/components/topbar.css"

function Topbar() {
  return (
    <header className="topbar">
      <div className="topbar__search">
        <Search size={18} className="topbar__search-icon" />

        <input
          type="text"
          placeholder="Search anything..."
        />

        <div className="topbar__shortcut">
          <Command size={12} />
          K
        </div>
      </div>

      <div className="topbar__actions">
        <button
          className="topbar__icon-button"
          aria-label="Notifications"
        >
          <Bell size={20} />
          <span className="topbar__notification-dot" />
        </button>

        <button className="topbar__profile">
          <div className="topbar__avatar">
            S
          </div>

          <div>
            <p className="topbar__profile-name">
              My Workspace
            </p>
            <p className="topbar__profile-description">
              Personal account
            </p>
          </div>

          <ChevronDown
            size={16}
            className="topbar__profile-chevron"
          />
        </button>
      </div>
    </header>
  )
}

export default Topbar
