
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom"

import Sidebar from "./components/layout/Sidebar"
import Topbar from "./components/layout/Topbar"

import Dashboard from "./pages/Dashboard"
import Learn from "@/pages/Learn"
import Workbench from "@/pages/Workbench"
import AILab from "@/pages/AILab"
import Projects from "@/pages/Projects"
import GeneralAgent from "./pages/GeneralAgent"
import KnowledgeAgent from "@/pages/KnowledgeAgent";


function App() {
  return (
    <BrowserRouter>
      <div className="relative flex h-dvh overflow-hidden bg-[var(--color-background)] text-[var(--color-text-primary)]">
        {/* Ambient background lighting */}
        <div
          className="pointer-events-none absolute -left-40 -top-40 size-[500px] rounded-full blur-[130px]"
          style={{ background: "var(--color-primary-glow)" }}
        />

        <div
          className="pointer-events-none absolute -bottom-60 right-0 size-[600px] rounded-full blur-[150px]"
          style={{ background: "var(--color-primary-soft)" }}
        />

        <Sidebar />

        <div className="relative z-10 flex min-w-0 flex-1 flex-col">
          <Topbar />

          <main className="min-h-0 flex-1 overflow-y-auto p-8">
            <Routes>
              <Route path="/" element={<Dashboard />} />
              <Route path="/learn" element={<Learn />} />
              <Route path="/workbench" element={<Workbench />} />
              <Route path="/ai-lab" element={<AILab />} />
              <Route path="/projects" element={<Projects />} />
              <Route path="*" element={<Navigate to="/" replace />} />
              <Route path="/ai-lab/general" element={<GeneralAgent />}/>
              <Route path="/ai-lab/knowledge" element={<KnowledgeAgent />}/>
            </Routes>
          </main>
        </div>
      </div>
    </BrowserRouter>
  )
}

export default App
