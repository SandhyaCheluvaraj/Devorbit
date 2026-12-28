import {
  BrowserRouter,
  Routes,
  Route,
  Navigate,
} from "react-router-dom";

import type { ComponentType } from "react";

import AppLayout from "./components/layout/AppLayout";
import { navigation } from "./config/navigation";

import { lazy, Suspense } from "react";
const StatForge = lazy(() => import("./pages/StatForge"));

// Existing pages
import Dashboard from "./pages/Dashboard";
import GeneralAgent from "./pages/GeneralAgent";
import KnowledgeAgent from "./pages/KnowledgeAgent";
import AILab from "./pages/AILab";
import Learn from "./pages/Learn";
import Projects from "./pages/Projects";
import Workbench from "./pages/Workbench";

const existingPages: Record<string, ComponentType> = {
  "/dashboard": Dashboard,
  "/assistant": GeneralAgent,
  "/agents/knowledge": KnowledgeAgent,
  "/lab/llm": AILab,
  "/learn": Learn,
  "/projects": Projects,
  "/workbench": Workbench,
};

function Placeholder({ title }: { title: string }) {
  return (
    <div>
      <h1 className="text-2xl font-semibold">{title}</h1>
      <p className="mt-2 text-zinc-400">
        Module under development.
      </p>
    </div>
  );
}

const pages = navigation.flatMap(
  (item) => item.children ?? [item]
);

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<AppLayout />}>
          <Route
            index
            element={<Navigate to="/dashboard" replace />}
          />

          {pages.map((page) => {
            if (!page.path) return null;

            const Component = existingPages[page.path];

            return (
              <Route
                key={page.path}
                path={page.path}
                element={
                  page.path.startsWith("/statforge")
                    ? <Suspense fallback={<div className="animate-pulse">Loading StatForge...</div>}><StatForge /></Suspense>
                    : Component
                    ? <Component />
                    : <Placeholder title={page.title} />
                }
              />
            );
          })}

          <Route path="/learn" element={<Learn />} />
          <Route path="/projects" element={<Projects />} />
          <Route path="/workbench" element={<Workbench />} />

          <Route
            path="*"
            element={<Navigate to="/dashboard" replace />}
          />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}