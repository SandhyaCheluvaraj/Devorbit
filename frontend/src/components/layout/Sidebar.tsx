import { useState } from "react";
import { NavLink, useLocation } from "react-router-dom";
import { ChevronDown, Orbit } from "lucide-react";
import { navigation } from "../../config/navigation";

export default function Sidebar() {
  const { pathname } = useLocation();

  const [expanded, setExpanded] = useState<string[]>(() =>
    navigation
      .filter((item) =>
        item.children?.some((child) => child.path === pathname)
      )
      .map((item) => item.title)
  );

  const toggle = (title: string) => {
    setExpanded((prev) =>
      prev.includes(title)
        ? prev.filter((item) => item !== title)
        : [...prev, title]
    );
  };

  const linkClass = ({ isActive }: { isActive: boolean }) =>
    `flex items-center gap-3 rounded-lg px-3 py-2.5
     text-sm transition-colors ${
       isActive
         ? "bg-[#093E78] text-[#D6C2A4]"
         : "text-zinc-400 hover:bg-white/5 hover:text-white"
     }`;

  return (
    <aside className="flex h-dvh w-72 shrink-0 flex-col
                      border-r border-white/10 bg-[#0B0B0C]">

      {/* Brand */}
      <div className="flex items-center gap-3 px-5 py-6">
        <Orbit className="h-9 w-9 text-[#D6C2A4]" />

        <div>
          <h1 className="text-lg font-semibold text-white">
            TwilightForge
          </h1>
          <p className="text-xs text-zinc-500">
            Enterprise AI Workspace
          </p>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 space-y-1 overflow-y-auto px-3 py-2">
        {navigation.map((item) => {
          const Icon = item.icon;
          const isExpanded = expanded.includes(item.title);

          if (!item.children && item.path) {
            return (
              <NavLink
                key={item.title}
                to={item.path}
                className={linkClass}
              >
                <Icon size={18} />
                {item.title}
              </NavLink>
            );
          }

          return (
            <div key={item.title}>
              <button
                type="button"
                onClick={() => toggle(item.title)}
                aria-expanded={isExpanded}
                className="flex w-full items-center gap-3
                           rounded-lg px-3 py-3 text-sm
                           text-zinc-400 hover:bg-white/5
                           hover:text-white"
              >
                <Icon size={18} />

                <span className="flex-1 text-left">
                  {item.title}
                </span>

                <ChevronDown
                  size={15}
                  className={`transition-transform ${
                    isExpanded ? "rotate-180" : ""
                  }`}
                />
              </button>

              {isExpanded && (
                <div className="ml-5 space-y-1 border-l
                                border-white/10 pl-3">
                  {item.children?.map((child) => {
                    const ChildIcon = child.icon;

                    return (
                      <NavLink
                        key={child.path}
                        to={child.path}
                        className={linkClass}
                      >
                        <ChildIcon size={16} />
                        {child.title}
                      </NavLink>
                    );
                  })}
                </div>
              )}
            </div>
          );
        })}
      </nav>

      {/* Footer */}
      <div className="border-t border-white/10 p-4">
        <p className="text-sm text-[#D6C2A4]">
          Workspace Admin
        </p>
        <p className="mt-1 text-xs text-zinc-500">
          Local Development
        </p>
      </div>
    </aside>
  );
}