/* ============================================================
   Patients — the record array, opened up.
   ============================================================ */

import { useMemo, useState } from "react";
import { Database, MousePointerClick, Plus, Search, Trash2, X } from "lucide-react";
import { WARDS, getPatientAt, linearSearch } from "../hospital.js";

const EMPTY_FORM = {
  name: "",
  age: "",
  phone: "",
  gender: "Female",
  ward: "Ward A",
  diagnosis: "",
};

export default function Patients({ state, actions }) {
  const [query, setQuery] = useState("");
  const [selected, setSelected] = useState(null);
  const [form, setForm] = useState(EMPTY_FORM);

  const result = useMemo(
    () => (query.trim() ? linearSearch(state.patients, query) : null),
    [state.patients, query],
  );

  const rows = useMemo(() => {
    if (!result) return state.patients.map((p, i) => ({ patient: p, index: i }));
    return result.indices.map((i) => ({ patient: state.patients[i], index: i }));
  }, [result, state.patients]);

  const active = selected === null ? null : getPatientAt(state.patients, selected);

  function submit(e) {
    e.preventDefault();
    if (!form.name.trim()) return;
    const index = actions.registerPatient(form);
    setForm(EMPTY_FORM);
    setSelected(index);
    setQuery("");
  }

  return (
    <div className="space-y-5">
      <div>
        <h2 className="text-2xl font-bold text-gray-900">Patient records</h2>
        <p className="mt-1 text-sm text-gray-500">
          A record is stored at a slot. Reading a slot is O(1); finding one by name is O(n).
        </p>
      </div>

      {/* search */}
      <section className="rounded-2xl border border-gray-200 bg-white p-5 shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2">
            <Search className="h-4 w-4 text-brand-600" />
            <h3 className="text-sm font-bold text-gray-900">Linear search</h3>
            {result && (
              <span className="rounded-full bg-amber-100 px-2 py-0.5 font-mono text-[10px] font-bold text-amber-700">
                {result.comparisons} comparisons · O(n)
              </span>
            )}
          </div>

          {query && (
            <button
              onClick={() => setQuery("")}
              className="flex items-center gap-1 rounded-lg border border-gray-200 px-2.5 py-1.5 text-xs font-medium text-gray-600 hover:bg-gray-50"
            >
              <X className="h-3.5 w-3.5" /> Clear
            </button>
          )}
        </div>

        <div className="mt-3 flex flex-col gap-2 sm:flex-row">
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search by name, record number, diagnosis or ward…"
            className="w-full rounded-xl border border-gray-200 px-4 py-2.5 text-sm outline-none transition focus:border-brand-500 focus:ring-2 focus:ring-brand-100"
          />
          <div className="flex shrink-0 items-center justify-center rounded-xl bg-gray-50 px-4 py-2.5 font-mono text-xs text-gray-500">
            {result
              ? `${result.indices.length} match(es) in ${result.scanned} slots`
              : `${state.patients.length} slots loaded`}
          </div>
        </div>

        <p className="mt-2 text-[11px] text-gray-400">
          The search does not know where the record is, so it starts at index 0 and walks
          forward. That is the honest O(n) cost of an unsorted array.
        </p>
      </section>

      <div className="grid gap-5 lg:grid-cols-3">
        {/* table */}
        <section className="rounded-2xl border border-gray-200 bg-white shadow-sm lg:col-span-2">
          <div className="flex items-center justify-between border-b border-gray-100 px-5 py-3">
            <h3 className="text-sm font-bold text-gray-900">
              {result ? "Search results" : "Stored records"}
            </h3>
            <span className="font-mono text-[11px] text-gray-400">
              patients.length = {state.patients.length}
            </span>
          </div>

          <div className="scroll-thin max-h-[560px] overflow-auto">
            <table className="w-full text-left text-sm">
              <thead className="sticky top-0 z-10 bg-white text-[11px] uppercase tracking-wide text-gray-400">
                <tr>
                  <th className="px-3 py-2 font-semibold">Slot</th>
                  <th className="px-3 py-2 font-semibold">Record</th>
                  <th className="px-3 py-2 font-semibold">Name</th>
                  <th className="px-3 py-2 font-semibold">Age</th>
                  <th className="hidden px-3 py-2 font-semibold sm:table-cell">Sex</th>
                  <th className="hidden px-3 py-2 font-semibold md:table-cell">Ward</th>
                  <th className="hidden px-3 py-2 font-semibold md:table-cell">Diagnosis</th>
                  <th className="px-3 py-2 text-right font-semibold"> </th>
                </tr>
              </thead>
              <tbody>
                {rows.map(({ patient, index }) => (
                  <tr
                    key={patient.regNo}
                    onClick={() => setSelected(index)}
                    className={`cursor-pointer border-t border-gray-100 transition hover:bg-brand-50/50 ${
                      selected === index ? "bg-brand-50" : ""
                    }`}
                  >
                    <td className="px-3 py-2 font-mono text-xs text-gray-400">[{index}]</td>
                    <td className="px-3 py-2 font-mono text-xs font-semibold text-gray-700">
                      {patient.regNo}
                    </td>
                    <td className="px-3 py-2 font-medium text-gray-900">{patient.name}</td>
                    <td className="px-3 py-2 text-gray-600">{patient.age}</td>
                    <td className="hidden px-3 py-2 text-gray-600 sm:table-cell">
                      {patient.gender}
                    </td>
                    <td className="hidden px-3 py-2 text-gray-600 md:table-cell">
                      {patient.ward}
                    </td>
                    <td className="hidden px-3 py-2 text-gray-600 md:table-cell">
                      {patient.diagnosis}
                    </td>
                    <td className="px-3 py-2 text-right">
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          actions.archive(index);
                          if (selected === index) setSelected(null);
                        }}
                        title="Archive this record"
                        className="rounded-lg p-1.5 text-gray-400 transition hover:bg-red-50 hover:text-red-600"
                      >
                        <Trash2 className="h-4 w-4" />
                      </button>
                    </td>
                  </tr>
                ))}
                {rows.length === 0 && (
                  <tr>
                    <td colSpan={8} className="px-3 py-10 text-center text-sm text-gray-400">
                      No record matches “{query}”.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </section>

        <div className="space-y-5">
          {/* direct access */}
          <section className="rounded-2xl border border-gray-200 bg-white p-5 shadow-sm">
            <div className="mb-3 flex items-center gap-2">
              <MousePointerClick className="h-4 w-4 text-brand-600" />
              <h3 className="text-sm font-bold text-gray-900">Direct access</h3>
            </div>

            {active ? (
              <div className="anim-rise space-y-3">
                <p className="rounded-lg bg-gray-900 px-3 py-2 font-mono text-[11px] text-brand-200">
                  const p = patients[{selected}];
                </p>
                <div>
                  <p className="text-lg font-bold text-gray-900">{active.name}</p>
                  <p className="font-mono text-xs text-gray-500">
                    record {active.regNo} · slot {selected}
                  </p>
                </div>
                <dl className="grid grid-cols-2 gap-2 text-xs">
                  {[
                    ["Age", active.age],
                    ["Sex", active.gender],
                    ["Ward", active.ward],
                    ["Doctor", active.doctor],
                    ["Phone", active.phone],
                    ["Status", active.status],
                  ].map(([label, value]) => (
                    <div key={label} className="rounded-lg bg-gray-50 px-2.5 py-1.5">
                      <dt className="text-[10px] uppercase tracking-wide text-gray-400">
                        {label}
                      </dt>
                      <dd className="truncate font-medium text-gray-800">{value}</dd>
                    </div>
                  ))}
                </dl>
                <p className="text-[11px] text-gray-500">
                  Diagnosis: <span className="font-medium text-gray-700">{active.diagnosis}</span>
                </p>
                <p className="rounded-lg bg-brand-50 px-3 py-2 text-[11px] font-medium text-brand-700">
                  One index, zero comparisons &rarr; O(1).
                </p>
              </div>
            ) : (
              <p className="rounded-xl border border-dashed border-gray-200 py-8 text-center text-xs text-gray-400">
                Click any row to jump straight to it.
              </p>
            )}
          </section>

          {/* add */}
          <section className="rounded-2xl border border-gray-200 bg-white p-5 shadow-sm">
            <div className="mb-3 flex items-center gap-2">
              <Plus className="h-4 w-4 text-brand-600" />
              <h3 className="text-sm font-bold text-gray-900">Register a patient</h3>
            </div>

            <form onSubmit={submit} className="space-y-2.5">
              <input
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
                placeholder="Full name"
                required
                className="w-full rounded-lg border border-gray-200 px-3 py-2 text-sm outline-none focus:border-brand-500 focus:ring-2 focus:ring-brand-100"
              />
              <div className="grid grid-cols-2 gap-2.5">
                <input
                  value={form.age}
                  onChange={(e) => setForm({ ...form, age: e.target.value })}
                  placeholder="Age"
                  type="number"
                  min="0"
                  className="w-full rounded-lg border border-gray-200 px-3 py-2 text-sm outline-none focus:border-brand-500 focus:ring-2 focus:ring-brand-100"
                />
                <select
                  value={form.gender}
                  onChange={(e) => setForm({ ...form, gender: e.target.value })}
                  className="w-full rounded-lg border border-gray-200 bg-white px-3 py-2 text-sm outline-none focus:border-brand-500"
                >
                  <option>Female</option>
                  <option>Male</option>
                  <option>Other</option>
                </select>
              </div>
              <input
                value={form.phone}
                onChange={(e) => setForm({ ...form, phone: e.target.value })}
                placeholder="Phone (e.g. 0241234567)"
                className="w-full rounded-lg border border-gray-200 px-3 py-2 text-sm outline-none focus:border-brand-500 focus:ring-2 focus:ring-brand-100"
              />
              <select
                value={form.ward}
                onChange={(e) => setForm({ ...form, ward: e.target.value })}
                className="w-full rounded-lg border border-gray-200 bg-white px-3 py-2 text-sm outline-none focus:border-brand-500"
              >
                {WARDS.map((w) => (
                  <option key={w.name}>{w.name}</option>
                ))}
              </select>
              <input
                value={form.diagnosis}
                onChange={(e) => setForm({ ...form, diagnosis: e.target.value })}
                placeholder="Diagnosis (optional)"
                className="w-full rounded-lg border border-gray-200 px-3 py-2 text-sm outline-none focus:border-brand-500 focus:ring-2 focus:ring-brand-100"
              />
              <button
                type="submit"
                className="flex w-full items-center justify-center gap-2 rounded-lg bg-brand-700 px-3 py-2.5 text-sm font-semibold text-white transition hover:bg-brand-600"
              >
                <Database className="h-4 w-4" />
                Append to patients[]
              </button>
              <p className="text-center text-[10px] text-gray-400">
                push writes at index {state.patients.length} — no shifting
              </p>
            </form>
          </section>
        </div>
      </div>
    </div>
  );
}
