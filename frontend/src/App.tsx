
import Sidebar from "./components/layout/Sidebar"
import Topbar from "./components/layout/Topbar"

function App() {
  return (
<div className="relative flex min-h-screen overflow-hidden bg-[var(--color-background)] text-[var(--color-text-primary)]">      {/* Ambient background lighting */}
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

        <main className="flex-1 p-8">
          <h1 className="text-2xl font-semibold tracking-tight">
            Welcome to TwilightForge
          </h1>

          <p className="mt-2 text-sm text-[#8FA9A2]">
            Learn. Experiment. Build.
          </p>
        </main>
      </div>
    </div>
  )
}

export default App
