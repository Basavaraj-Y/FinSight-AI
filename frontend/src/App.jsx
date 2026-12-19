import { Route, Routes } from "react-router-dom";

function PhaseOneHome() {
  return (
    <main className="mx-auto flex min-h-screen max-w-3xl flex-col justify-center px-6">
      <p className="text-sm font-medium tracking-widest text-emerald-400 uppercase">
        FinSight AI
      </p>
      <h1 className="mt-3 text-4xl font-semibold text-white">
        Personal finance intelligence
      </h1>
      <p className="mt-4 max-w-xl text-slate-300">
        Phase 1 is the project foundation: Django, PostgreSQL, and this React
        scaffold. Login, transactions, and ML insights arrive in later phases.
      </p>
      <p className="mt-8 text-sm text-slate-500">
        Backend health: <code className="text-emerald-300">/api/health/</code>
      </p>
    </main>
  );
}

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<PhaseOneHome />} />
    </Routes>
  );
}
