/* ============================================================
   App.jsx — the shell: state, autopilot timer, navigation.
   ============================================================ */

import { useCallback, useEffect, useState } from "react";
import { NavLink, Route, Routes } from "react-router-dom";
import { Activity, CalendarClock, Database, FlaskConical, LayoutDashboard, Users } from "lucide-react";
import {
  addPatient,
  archivePatient,
  bookAppointment,
  callNextPatient,
  createInitialState,
  runCycle,
} from "./hospital.js";
import Dashboard from "./pages/Dashboard.jsx";
import Patients from "./pages/Patients.jsx";
import Appointments from "./pages/Appointments.jsx";
import Lab from "./pages/Lab.jsx";

const NAV = [
  { to: "/", label: "Dashboard", icon: LayoutDashboard, end: true },
  { to: "/patients", label: "Patients", icon: Users },
  { to: "/appointments", label: "Appointments", icon: CalendarClock },
  { to: "/lab", label: "Array Lab", icon: FlaskConical },
];

const TONE = {
  ok: "border-emerald-200 bg-emerald-50 text-emerald-800",
  warn: "border-amber-200 bg-amber-50 text-amber-800",
};

export default function App() {
  const [state, setState] = useState(createInitialState);
  const [auto, setAuto] = useState(false);
  const [speed, setSpeed] = useState(2500);
  const [toast, setToast] = useState(null);

  const notify = useCallback((message, tone = "ok") => {
    setToast({ id: Date.now(), message, tone });
  }, []);

  useEffect(() => {
    if (!toast) return;
    const timer = setTimeout(() => setToast(null), 3600);
    return () => clearTimeout(timer);
  }, [toast]);

  // the autopilot: one array tick every few seconds
  useEffect(() => {
    if (!auto) return;
    const timer = setInterval(() => setState((prev) => runCycle(prev)), speed);
    return () => clearInterval(timer);
  }, [auto, speed]);

  const actions = {
    step() {
      setState((prev) => runCycle(prev));
      notify("One cycle executed — queue moved, rooms advanced");
    },
    reset() {
      setAuto(false);
      setState(createInitialState());
      notify("Hospital reset to the seeded arrays");
    },
    registerPatient(data) {
      const result = addPatient(state.patients, data, state.nextRegNo);
      setState({
        ...state,
        patients: result.patients,
        nextRegNo: state.nextRegNo + 1,
      });
      notify(`${result.patient.name} pushed at patients[${result.index}] — O(1)`);
      return result.index;
    },
    archive(index) {
      const result = archivePatient(state.patients, index);
      if (!result.removed) return;
      setState({ ...state, patients: result.patients });
      notify(
        `Record ${result.removed.regNo} archived · ${result.shifted} record(s) shifted left — O(n)`,
        "warn",
      );
    },
    book(payload) {
      const result = bookAppointment(state, payload);
      if (!result.ok) {
        notify(result.message, "warn");
        return false;
      }
      setState(result.state);
      notify(result.message);
      return true;
    },
    callNext() {
      const result = callNextPatient(state);
      if (!result.ok) {
        notify(result.message, "warn");
        return;
      }
      setState(result.state);
      notify(result.message);
    },
  };

  return (
    <div className="min-h-screen">
      <header className="sticky top-0 z-30 border-b border-gray-200 bg-white/90 backdrop-blur-md">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-3 px-4 py-3">
          <div className="flex items-center gap-3">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-brand-700 text-white">
              <Activity className="h-5 w-5" />
            </div>
            <div className="leading-tight">
              <h1 className="text-base font-bold text-gray-900">MediTrack</h1>
              <p className="text-[11px] text-gray-500">Hospital records, built on arrays</p>
            </div>
          </div>

          <nav className="order-3 flex w-full items-center gap-1 overflow-x-auto sm:order-2 sm:w-auto">
            {NAV.map(({ to, label, icon: Icon, end }) => (
              <NavLink
                key={to}
                to={to}
                end={end}
                className={({ isActive }) =>
                  `flex items-center gap-2 whitespace-nowrap rounded-lg px-3 py-2 text-sm font-medium transition ${
                    isActive
                      ? "bg-brand-50 text-brand-700"
                      : "text-gray-500 hover:bg-gray-50 hover:text-gray-900"
                  }`
                }
              >
                <Icon className="h-4 w-4" />
                {label}
              </NavLink>
            ))}
          </nav>

          <div className="order-2 flex items-center gap-2 sm:order-3">
            <span className="hidden items-center gap-1.5 rounded-lg border border-gray-200 px-2.5 py-1.5 text-[11px] font-medium text-gray-500 sm:flex">
              <Database className="h-3.5 w-3.5 text-brand-600" />
              Array engine
            </span>
            <span className="rounded-lg bg-gray-900 px-2.5 py-1.5 font-mono text-[11px] font-semibold text-white">
              cycle {state.cycle}
            </span>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-7xl px-4 py-6">
        <Routes>
          <Route
            path="/"
            element={
              <Dashboard
                state={state}
                auto={auto}
                setAuto={setAuto}
                speed={speed}
                setSpeed={setSpeed}
                actions={actions}
              />
            }
          />
          <Route path="/patients" element={<Patients state={state} actions={actions} />} />
          <Route
            path="/appointments"
            element={<Appointments state={state} actions={actions} />}
          />
          <Route path="/lab" element={<Lab />} />
        </Routes>
      </main>

      <footer className="mx-auto max-w-7xl px-4 pb-8 text-center text-xs text-gray-400">
        Data Structures assignment · Group 13&ndash;18 · Array &mdash; records live in
        <span className="font-mono text-brand-700"> patients[]</span>
      </footer>

      {toast && (
        <div
          key={toast.id}
          className={`anim-toast fixed bottom-5 left-1/2 z-50 w-[calc(100%-2rem)] max-w-md -translate-x-1/2 rounded-xl border px-4 py-3 text-sm font-medium shadow-lg ${
            TONE[toast.tone] || TONE.ok
          }`}
        >
          <div className="flex items-start justify-between gap-3">
            <span>{toast.message}</span>
            <button
              onClick={() => setToast(null)}
              className="shrink-0 rounded p-0.5 text-xs opacity-60 hover:bg-black/5 hover:opacity-100"
              aria-label="Dismiss"
            >
              ✕
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
