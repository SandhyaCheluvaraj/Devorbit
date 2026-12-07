
import { useState } from "react"
import { NavLink } from "react-router-dom"
import {
  Home,
  BookOpen,
  Code2,
  BrainCircuit,
  FolderKanban,
  ChevronLeft,
  ChevronRight,
  Sparkles,
  Bot,
  BookOpenText,
} from "lucide-react"

import "@/styles/components/sidebar.css"

const navigationItems = [
  { label: "Home", icon: Home, path: "/" },
  { label: "Learn", icon: BookOpen, path: "/learn" },
  { label: "Workbench", icon: Code2, path: "/workbench" },
  { label: "AI Lab", icon: BrainCircuit, path: "/ai-lab" },
  { label: "General Agent", icon: Bot, path: "/ai-lab/general" },
  {
    label: "Knowledge Agent",
    icon: BookOpenText,
    path: "/ai-lab/knowledge",
  },
  { label: "Projects", icon: FolderKanban, path: "/projects" },
]

function Sidebar() {
  const [collapsed, setCollapsed] = useState(false)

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
          <span className="sidebar__brand">DevOrbit</span>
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

          return (
            <NavLink
              key={item.path}
              to={item.path}
              end={item.path === "/"}
              title={collapsed ? item.label : undefined}
              className={({ isActive }) =>
                `sidebar__item ${
                  isActive ? "sidebar__item--active" : ""
                }`
              }
            >
              <Icon size={20} />
              {!collapsed && <span>{item.label}</span>}
            </NavLink>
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
