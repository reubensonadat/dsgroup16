/* ============================================================
   Dashboard — the live picture of the arrays.
   ============================================================ */

import {
  BedDouble,
  Clock3,
  Database,
  Pause,
  Play,
  RotateCcw,
  StepForward,
  Stethoscope,
  Users,
  Zap,
} from "lucide-react";
import { queueTickets } from "../hospital.js";

const TAG_STYLE = {
  SYSTEM: "bg-gray-100 text-gray-600",
  TRIAGE: "bg-violet-100 text-violet-700",
  ADMIT: "bg-red-100 text-red-700",
  DISCHARGE: "bg-emerald-100 text-emerald-700",
  CALL: "bg-blue-100 text-blue-700",
  BOOK: "bg-amber-100 text-amber-700",
};

const SEVERITY_STYLE = {
  1: "bg-red-100 text-red-700",
  2: "bg-amber-100 text-amber-700",
  3: "bg-gray-100 text-gray-600",
};
const SEVERITY_LABEL = { 1: "Emergency", 2: "Urgent", 3: "Normal" };

function Stat({ label, value, note, icon: Icon }) {
  return (
    <div className="rounded-2xl border border-gray-200 bg-white p-4 shadow-sm">
      <div className="flex items-start justify-between">
        <div>
          <p className="text-[11px] font-semibold uppercase tracking-wide text-gray-400">
            {label}
          </p>
          <p className="mt-1 text-2xl font-bold text-gray-900">{value}</p>
          <p className="mt-0.5 text-[11px] text-gray-400">{note}</p>
        </div>
        <div className="rounded-xl bg-brand-50 p-2 text-brand-700">
          <Icon className="h-5 w-5" />
        </div>
      </div>
    </div>
  );
}

export default function Dashboard({ state, auto, setAuto, speed, setSpeed, actions }) {
  const waiting = state.queue.count;
  const inSession = state.rooms.filter((r) => r.status === "IN_SESSION");
  const bedsUsed = state.beds.flat().filter((b) => b.regNo !== null).length;
  const totalBeds = state.beds.length * state.beds[0].length;

  const waitingSet = new Set(queueTickets(state.queue).map((t) => t.patientRegNo));
  const sessionSet = new Set(inSession.map((r) => r.ticket.patientRegNo));

  return (
    <div className="space-y-5">
      {/* title + autopilot controls */}
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">Hospital overview</h2>
          <p className="mt-1 text-sm text-gray-500">
            Every number below is read straight out of an array.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <div className="flex items-center gap-2 rounded-xl border border-gray-200 bg-white px-3 py-2">
            <span className="text-xs text-gray-400">Tick</span>
            <select
              value={speed}
              onChange={(e) => setSpeed(Number(e.target.value))}
              className="bg-transparent text-sm font-medium text-gray-700 outline-none"
            >
              <option value={1200}>1.2s</option>
              <option value={2500}>2.5s</option>
              <option value={4000}>4s</option>
            </select>
          </div>

          <button
            onClick={actions.step}
            className="flex items-center gap-2 rounded-xl border border-gray-200 bg-white px-3.5 py-2 text-sm font-medium text-gray-700 transition hover:bg-gray-50"
          >
            <StepForward className="h-4 w-4" />
            Step
          </button>

          <button
            onClick={() => setAuto(!auto)}
            className={`flex items-center gap-2 rounded-xl px-4 py-2 text-sm font-semibold text-white transition ${
              auto ? "bg-gray-900 hover:bg-black" : "bg-brand-700 hover:bg-brand-600"
            }`}
          >
            {auto ? <Pause className="h-4 w-4" /> : <Play className="h-4 w-4" />}
            {auto ? "Pause" : "Autopilot"}
          </button>

          <button
            onClick={actions.reset}
            title="Reset demo data"
            className="rounded-xl border border-gray-200 bg-white p-2 text-gray-500 transition hover:bg-gray-50 hover:text-gray-800"
          >
            <RotateCcw className="h-4 w-4" />
          </button>
        </div>
      </div>

      {/* stats */}
      <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
        <Stat
          label="Records"
          value={state.patients.length}
          note="patients[] · contiguous"
          icon={Database}
        />
        <Stat label="Waiting" value={waiting} note="circular queue" icon={Clock3} />
        <Stat label="In session" value={inSession.length} note="of 3 rooms" icon={Stethoscope} />
        <Stat
          label="Beds used"
          value={`${bedsUsed}/${totalBeds}`}
          note="beds[4][6]"
          icon={BedDouble}
        />
      </div>

      {/* the array itself */}
      <section className="rounded-2xl border border-gray-200 bg-white p-5 shadow-sm">
        <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
          <div>
            <h3 className="text-sm font-bold text-gray-900">patients[] — the record array</h3>
            <p className="text-xs text-gray-400">
              One contiguous block. <span className="font-mono">patients[7]</span> is one jump,
              not a search.
            </p>
          </div>
          <div className="flex items-center gap-3 text-[11px] text-gray-500">
            <span className="flex items-center gap-1.5">
              <span className="h-2 w-2 rounded-full bg-brand-500" /> waiting
            </span>
            <span className="flex items-center gap-1.5">
              <span className="h-2 w-2 rounded-full bg-amber-500" /> in session
            </span>
          </div>
        </div>

        <div className="scroll-thin -mx-1 flex gap-2 overflow-x-auto px-1 pb-2">
          {state.patients.map((p, i) => {
            const isWaiting = waitingSet.has(p.regNo);
            const isSession = sessionSet.has(p.regNo);
            return (
              <div
                key={p.regNo}
                title={`${p.name} · ${p.diagnosis}`}
                className={`w-[74px] shrink-0 rounded-xl border px-2 py-2 transition ${
                  isSession
                    ? "border-amber-300 bg-amber-50"
                    : isWaiting
                      ? "border-brand-300 bg-brand-50"
                      : "border-gray-200 bg-white hover:border-gray-300"
                }`}
              >
                <div className="font-mono text-[10px] text-gray-400">[{i}]</div>
                <div className="mt-0.5 truncate text-[11px] font-semibold text-gray-800">
                  {p.name.split(" ")[0]}
                </div>
                <div className="truncate font-mono text-[10px] text-gray-400">{p.regNo}</div>
              </div>
            );
          })}
        </div>
        <p className="mt-1 text-[11px] text-gray-400">
          index 0 &rarr; {state.patients.length - 1} ·{" "}
          <span className="font-mono">length = {state.patients.length}</span>
        </p>
      </section>

      {/* rooms */}
      <section className="rounded-2xl border border-gray-200 bg-white p-5 shadow-sm">
        <div className="mb-4 flex items-center justify-between">
          <h3 className="text-sm font-bold text-gray-900">Consultation rooms</h3>
          <span className="text-[11px] text-gray-400">rooms[] · array of 3</span>
        </div>

        <div className="grid gap-3 sm:grid-cols-2 md:grid-cols-3">
          {state.rooms.map((room) => (
            <div
              key={room.room}
              className={`rounded-xl border p-4 transition ${
                room.status === "IN_SESSION"
                  ? "border-brand-200 bg-brand-50/60"
                  : "border-dashed border-gray-200 bg-gray-50/60"
              }`}
            >
              <div className="flex items-center justify-between">
                <span className="text-sm font-bold text-gray-900">{room.room}</span>
                <span
                  className={`rounded-full px-2 py-0.5 text-[10px] font-bold ${
                    room.status === "IN_SESSION"
                      ? "bg-emerald-100 text-emerald-700"
                      : "bg-gray-200 text-gray-500"
                  }`}
                >
                  {room.status === "IN_SESSION" ? "IN SESSION" : "IDLE"}
                </span>
              </div>
              <p className="mt-1 text-[11px] text-gray-500">
                {room.doctorName} · {room.specialty}
              </p>

              {room.status === "IN_SESSION" && room.ticket ? (
                <div className="mt-3 space-y-2">
                  <div className="flex items-center justify-between text-xs">
                    <span className="font-mono font-semibold text-brand-700">
                      {room.ticket.ticket}
                    </span>
                    <span
                      className={`rounded-full px-2 py-0.5 text-[10px] font-bold ${
                        SEVERITY_STYLE[room.ticket.severity]
                      }`}
                    >
                      {SEVERITY_LABEL[room.ticket.severity]}
                    </span>
                  </div>
                  <p className="truncate text-sm font-medium text-gray-800">
                    {room.ticket.patientName}
                  </p>
                  <p className="truncate text-[11px] text-gray-500">{room.ticket.reason}</p>
                  <div className="h-1.5 overflow-hidden rounded-full bg-white">
                    <div
                      className="h-full rounded-full bg-brand-500 transition-all duration-500"
                      style={{ width: `${room.progress}%` }}
                    />
                  </div>
                </div>
              ) : (
                <p className="mt-4 rounded-lg border border-dashed border-gray-200 bg-white py-3 text-center text-[11px] text-gray-400">
                  waiting for the next ticket
                </p>
              )}
            </div>
          ))}
        </div>
      </section>

      <div className="grid gap-5 lg:grid-cols-3">
        {/* beds */}
        <section className="rounded-2xl border border-gray-200 bg-white p-5 shadow-sm lg:col-span-2">
          <div className="mb-4 flex items-center justify-between">
            <h3 className="text-sm font-bold text-gray-900">Ward beds</h3>
            <span className="font-mono text-[11px] text-gray-400">beds[row][col]</span>
          </div>

          <div className="grid gap-3 sm:grid-cols-2">
            {state.beds.map((row, r) => (
              <div key={r} className="rounded-xl border border-gray-100 bg-gray-50/60 p-3">
                <p className="mb-2 text-[11px] font-semibold text-gray-500">
                  <span className="font-mono text-gray-400">[{r}]</span>{" "}
                  {row[0].wardName}
                </p>
                <div className="grid grid-cols-3 gap-1.5">
                  {row.map((bed, c) => (
                    <div
                      key={bed.code}
                      title={`beds[${r}][${c}]`}
                      className={`rounded-lg border px-1.5 py-2 text-center ${
                        bed.regNo !== null
                          ? "border-red-200 bg-red-50"
                          : "border-emerald-200 bg-emerald-50"
                      }`}
                    >
                      <p className="font-mono text-[11px] font-bold text-gray-700">{bed.code}</p>
                      <p className="truncate text-[10px] text-gray-500">
                        {bed.regNo !== null ? bed.patientName.split(" ")[0] : "free"}
                      </p>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </section>

        {/* complexity card */}
        <section className="rounded-2xl border border-gray-200 bg-white p-5 shadow-sm">
          <div className="mb-3 flex items-center gap-2">
            <Zap className="h-4 w-4 text-brand-600" />
            <h3 className="text-sm font-bold text-gray-900">Cost of each operation</h3>
          </div>
          <ul className="space-y-2 text-xs">
            {[
              ["patients[i]", "read one slot", "O(1)"],
              ["patients.push(p)", "append a record", "O(1)"],
              ["patients.splice(i, 1)", "archive + shift", "O(n)"],
              ["scan for a name", "compare every slot", "O(n)"],
              ["queue enqueue / dequeue", "write front or rear", "O(1)"],
              ["beds[r][c]", "2D index", "O(1)"],
            ].map(([op, note, cost]) => (
              <li
                key={op}
                className="flex items-center justify-between gap-2 rounded-lg bg-gray-50 px-3 py-2"
              >
                <div className="min-w-0">
                  <p className="truncate font-mono text-[11px] font-semibold text-gray-800">
                    {op}
                  </p>
                  <p className="text-[10px] text-gray-400">{note}</p>
                </div>
                <span
                  className={`shrink-0 rounded-md px-1.5 py-0.5 font-mono text-[10px] font-bold ${
                    cost === "O(1)"
                      ? "bg-brand-100 text-brand-700"
                      : "bg-amber-100 text-amber-700"
                  }`}
                >
                  {cost}
                </span>
              </li>
            ))}
          </ul>
        </section>
      </div>

      {/* log */}
      <section className="rounded-2xl border border-gray-200 bg-white p-5 shadow-sm">
        <div className="mb-3 flex items-center justify-between">
          <h3 className="text-sm font-bold text-gray-900">Automation log</h3>
          <span className="text-[11px] text-gray-400">newest first · capped at 30</span>
        </div>

        <div className="scroll-thin max-h-72 space-y-2 overflow-y-auto pr-1">
          {state.log.map((entry) => (
            <div
              key={entry.id}
              className="anim-rise flex items-start gap-3 rounded-xl border border-gray-100 bg-gray-50/70 px-3 py-2.5"
            >
              <span className="mt-0.5 shrink-0 font-mono text-[10px] text-gray-400">
                {entry.time}
              </span>
              <span
                className={`shrink-0 rounded px-1.5 py-0.5 text-[9px] font-bold tracking-wide ${
                  TAG_STYLE[entry.tag] || TAG_STYLE.SYSTEM
                }`}
              >
                {entry.tag}
              </span>
              <div className="min-w-0 flex-1">
                <p className="text-xs font-semibold text-gray-800">{entry.title}</p>
                <p className="mt-0.5 text-[11px] leading-snug text-gray-500">{entry.detail}</p>
              </div>
              <span className="hidden shrink-0 rounded-md bg-white px-1.5 py-0.5 font-mono text-[10px] text-gray-500 sm:block">
                {entry.cost}
              </span>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
