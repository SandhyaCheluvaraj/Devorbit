
import { useState } from "react"
import {
  Home,
  BookOpen,
  Code2,
  BrainCircuit,
  FolderKanban,
  ChevronLeft,
  ChevronRight,
  Sparkles,
} from "lucide-react"

import "@/styles/components/sidebar.css"

const navigationItems = [
  { label: "Home", icon: Home },
  { label: "Learn", icon: BookOpen },
  { label: "Workbench", icon: Code2 },
  { label: "AI Lab", icon: BrainCircuit },
  { label: "Projects", icon: FolderKanban },
]

function Sidebar() {
  const [collapsed, setCollapsed] = useState(false)
  const [activeItem, setActiveItem] = useState("Home")

  return (
    <aside
      className={`sidebar ${
        collapsed ? "sidebar--collapsed" : ""
      }`}
    >
      <div className="sidebar__header">
        <div className="sidebar__logo">
          <Sparkles size={21} />
        </div>

        {!collapsed && (
          <span className="sidebar__brand">
            TwilightForge
          </span>
        )}
      </div>

      <nav className="sidebar__nav">
        {!collapsed && (
          <p className="sidebar__section-label">
            Workspace
          </p>
        )}

        {navigationItems.map((item) => {
          const Icon = item.icon
          const isActive = activeItem === item.label

          return (
            <button
              key={item.label}
              onClick={() => setActiveItem(item.label)}
              title={collapsed ? item.label : undefined}
              className={`sidebar__item ${
                isActive ? "sidebar__item--active" : ""
              }`}
            >
              <Icon size={20} />

              {!collapsed && <span>{item.label}</span>}
            </button>
          )
        })}
      </nav>

      <div className="sidebar__footer">
        <button
          onClick={() => setCollapsed(!collapsed)}
          className="sidebar__collapse"
        >
          {collapsed ? (
            <ChevronRight size={20} />
          ) : (
            <ChevronLeft size={20} />
          )}

          {!collapsed && <span>Collapse sidebar</span>}
        </button>
      </div>
    </aside>
  )
}

export default Sidebar
