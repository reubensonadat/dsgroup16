/* ============================================================
   Appointments — the circular array queue.
   ============================================================ */

import { useState } from "react";
import { ArrowRight, CalendarPlus, PhoneCall, RotateCcw, Zap } from "lucide-react";
import { DOCTORS, REASONS, SEVERITY_LABEL, queueTickets } from "../hospital.js";

const SEVERITY_STYLE = {
  1: "bg-red-100 text-red-700",
  2: "bg-amber-100 text-amber-700",
  3: "bg-gray-100 text-gray-600",
};

export default function Appointments({ state, actions }) {
  const [regNo, setRegNo] = useState(String(state.patients[0]?.regNo ?? ""));
  const [reasonIdx, setReasonIdx] = useState(0);
  const [doctorIdx, setDoctorIdx] = useState(0);

  const queue = state.queue;
  const ordered = queueTickets(queue);
  const next = ordered[0] || null;
  const reason = REASONS[reasonIdx];

  function book(priority) {
    const ok = actions.book({
      patientRegNo: Number(regNo),
      reasonLabel: reason.label,
      severity: reason.severity,
      doctorIdx,
      priority,
    });
    if (ok && priority) setReasonIdx(0);
  }

  return (
    <div className="space-y-5">
      <div>
        <h2 className="text-2xl font-bold text-gray-900">Appointment queue</h2>
        <p className="mt-1 text-sm text-gray-500">
          A circular array of {queue.capacity} slots. Nothing ever shifts &mdash; the front and
          rear pointers wrap with <span className="font-mono">%</span>.
        </p>
      </div>

      <div className="grid gap-5 lg:grid-cols-3">
        {/* booking */}
        <section className="rounded-2xl border border-gray-200 bg-white p-5 shadow-sm">
          <div className="mb-3 flex items-center gap-2">
            <CalendarPlus className="h-4 w-4 text-brand-600" />
            <h3 className="text-sm font-bold text-gray-900">Book a ticket</h3>
          </div>

          <div className="space-y-2.5">
            <div>
              <label className="mb-1 block text-[11px] font-semibold text-gray-500">
                Patient
              </label>
              <select
                value={regNo}
                onChange={(e) => setRegNo(e.target.value)}
                className="w-full rounded-lg border border-gray-200 bg-white px-3 py-2 text-sm outline-none focus:border-brand-500"
              >
                {state.patients.map((p) => (
                  <option key={p.regNo} value={p.regNo}>
                    {p.regNo} — {p.name}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="mb-1 block text-[11px] font-semibold text-gray-500">
                Reason for visit
              </label>
              <select
                value={reasonIdx}
                onChange={(e) => setReasonIdx(Number(e.target.value))}
                className="w-full rounded-lg border border-gray-200 bg-white px-3 py-2 text-sm outline-none focus:border-brand-500"
              >
                {REASONS.map((r, i) => (
                  <option key={r.label} value={i}>
                    {r.label}
                  </option>
                ))}
              </select>
              <p className="mt-1.5 flex items-center gap-2 text-[11px] text-gray-400">
                auto-triage:
                <span
                  className={`rounded-full px-2 py-0.5 text-[10px] font-bold ${
                    SEVERITY_STYLE[reason.severity]
                  }`}
                >
                  {SEVERITY_LABEL[reason.severity]}
                </span>
              </p>
            </div>

            <div>
              <label className="mb-1 block text-[11px] font-semibold text-gray-500">
                Doctor
              </label>
              <select
                value={doctorIdx}
                onChange={(e) => setDoctorIdx(Number(e.target.value))}
                className="w-full rounded-lg border border-gray-200 bg-white px-3 py-2 text-sm outline-none focus:border-brand-500"
              >
                {DOCTORS.map((d, i) => (
                  <option key={d.name} value={i}>
                    {d.name} · {d.room}
                  </option>
                ))}
              </select>
            </div>

            <button
              onClick={() => book(false)}
              className="flex w-full items-center justify-center gap-2 rounded-lg bg-brand-700 px-3 py-2.5 text-sm font-semibold text-white transition hover:bg-brand-600"
            >
              <ArrowRight className="h-4 w-4" />
              Enqueue at rear · O(1)
            </button>

            <button
              onClick={() => book(true)}
              className="flex w-full items-center justify-center gap-2 rounded-lg border border-amber-300 bg-amber-50 px-3 py-2.5 text-sm font-semibold text-amber-800 transition hover:bg-amber-100"
            >
              <Zap className="h-4 w-4" />
              Insert by severity · O(n)
            </button>

            <p className="text-[10px] leading-relaxed text-gray-400">
              The insert is the one exception to O(1). It rebuilds the ring in triage order, so
              every ticket behind the insertion point shifts one slot. A Normal case still lands
              at the rear.
            </p>
          </div>
        </section>

        {/* ring */}
        <section className="rounded-2xl border border-gray-200 bg-white p-5 shadow-sm lg:col-span-2">
          <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
            <div>
              <h3 className="text-sm font-bold text-gray-900">queue.items[] — physical slots</h3>
              <p className="text-xs text-gray-400">
                front = {queue.front} · rear = {queue.rear} · count = {queue.count} /{" "}
                {queue.capacity}
              </p>
            </div>
            <button
              onClick={actions.callNext}
              className="flex items-center gap-2 rounded-lg bg-gray-900 px-3.5 py-2 text-xs font-semibold text-white transition hover:bg-black"
            >
              <PhoneCall className="h-3.5 w-3.5" />
              Call next
            </button>
          </div>

          <div className="grid grid-cols-3 gap-2 sm:grid-cols-4 md:grid-cols-6">
            {queue.items.map((ticket, i) => {
              const isFront = queue.count > 0 && i === queue.front;
              const isRear = i === queue.rear;
              return (
                <div
                  key={i}
                  className={`relative rounded-xl border px-2 py-2.5 transition ${
                    ticket
                      ? "border-brand-300 bg-brand-50"
                      : "border-dashed border-gray-200 bg-gray-50/60"
                  } ${isFront ? "ring-2 ring-brand-500" : ""}`}
                >
                  <p className="font-mono text-[10px] text-gray-400">[{i}]</p>
                  <p
                    className={`truncate font-mono text-xs font-bold ${
                      ticket ? "text-gray-800" : "text-gray-300"
                    }`}
                  >
                    {ticket ? ticket.ticket.replace("APT-", "") : "—"}
                  </p>
                  <p className="mt-0.5 h-3 truncate text-[9px] font-semibold">
                    {isFront && <span className="text-brand-700">front</span>}
                    {isRear && (
                      <span className={isFront ? "text-gray-400" : "text-amber-600"}>
                        {isFront ? " · rear" : "rear"}
                      </span>
                    )}
                  </p>
                </div>
              );
            })}
          </div>

          <div className="mt-4 flex flex-wrap items-center gap-2 rounded-xl bg-gray-50 px-3 py-2.5 text-[11px] text-gray-500">
            <span className="font-semibold text-gray-700">Next up:</span>
            {next ? (
              <>
                <span className="rounded-md bg-white px-2 py-0.5 font-mono font-bold text-brand-700">
                  {next.ticket}
                </span>
                <span>{next.patientName}</span>
                <span
                  className={`rounded-full px-2 py-0.5 text-[10px] font-bold ${
                    SEVERITY_STYLE[next.severity]
                  }`}
                >
                  {SEVERITY_LABEL[next.severity]}
                </span>
              </>
            ) : (
              <span>the queue is empty</span>
            )}
            <span className="ml-auto hidden font-mono text-[10px] text-gray-400 sm:block">
              dequeue: items[front] → front = (front + 1) % {queue.capacity}
            </span>
          </div>
        </section>
      </div>

      {/* logical order */}
      <section className="rounded-2xl border border-gray-200 bg-white shadow-sm">
        <div className="flex items-center justify-between border-b border-gray-100 px-5 py-3">
          <h3 className="text-sm font-bold text-gray-900">Logical order</h3>
          <span className="text-[11px] text-gray-400">read from front to rear, wrapping at 12</span>
        </div>

        <div className="scroll-thin overflow-x-auto">
          <table className="w-full min-w-[640px] text-left text-sm">
            <thead className="text-[11px] uppercase tracking-wide text-gray-400">
              <tr>
                <th className="px-5 py-2 font-semibold">#</th>
                <th className="px-3 py-2 font-semibold">Ticket</th>
                <th className="px-3 py-2 font-semibold">Patient</th>
                <th className="px-3 py-2 font-semibold">Severity</th>
                <th className="px-3 py-2 font-semibold">Reason</th>
                <th className="px-3 py-2 font-semibold">Doctor</th>
                <th className="px-3 py-2 font-semibold">Booked</th>
              </tr>
            </thead>
            <tbody>
              {ordered.map((t, i) => (
                <tr
                  key={t.ticket}
                  className={`border-t border-gray-100 ${i === 0 ? "bg-brand-50/60" : ""}`}
                >
                  <td className="px-5 py-2 font-mono text-xs text-gray-400">{i + 1}</td>
                  <td className="px-3 py-2 font-mono text-xs font-semibold text-gray-800">
                    {t.ticket}
                  </td>
                  <td className="px-3 py-2 font-medium text-gray-900">{t.patientName}</td>
                  <td className="px-3 py-2">
                    <span
                      className={`rounded-full px-2 py-0.5 text-[10px] font-bold ${
                        SEVERITY_STYLE[t.severity]
                      }`}
                    >
                      {SEVERITY_LABEL[t.severity]}
                    </span>
                  </td>
                  <td className="px-3 py-2 text-gray-600">{t.reason}</td>
                  <td className="px-3 py-2 text-gray-600">{DOCTORS[t.doctorIdx]?.name}</td>
                  <td className="px-3 py-2 font-mono text-xs text-gray-400">{t.bookedAt}</td>
                </tr>
              ))}
              {ordered.length === 0 && (
                <tr>
                  <td colSpan={7} className="px-5 py-10 text-center text-sm text-gray-400">
                    Nobody is waiting. The ring is empty.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </section>

      {/* cost explainer */}
      <section className="rounded-2xl border border-gray-200 bg-white p-5 shadow-sm">
        <div className="mb-3 flex items-center gap-2">
          <RotateCcw className="h-4 w-4 text-brand-600" />
          <h3 className="text-sm font-bold text-gray-900">Why a circular array</h3>
        </div>
        <div className="grid gap-3 text-xs text-gray-600 sm:grid-cols-3">
          <div className="rounded-xl bg-gray-50 p-3">
            <p className="mb-1 font-semibold text-gray-800">A plain array queue</p>
            <p>
              Removing from the front would shift every remaining ticket left &mdash; O(n) per
              patient.
            </p>
          </div>
          <div className="rounded-xl bg-gray-50 p-3">
            <p className="mb-1 font-semibold text-gray-800">A circular array</p>
            <p>
              Front and rear are just two integers. Dequeue moves front forward and wraps, so it
              stays O(1).
            </p>
          </div>
          <div className="rounded-xl bg-gray-50 p-3">
            <p className="mb-1 font-semibold text-gray-800">Reuse of slots</p>
            <p>
              Slot 11 is followed by slot 0, so freed space at the front is reused instead of
              wasted.
            </p>
          </div>
        </div>
      </section>
    </div>
  );
}
