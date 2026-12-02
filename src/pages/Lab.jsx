/* ============================================================
   Array Lab — a sandbox where the array is the interface.
   Nothing here touches the hospital; it is a separate array so
   an examiner can poke at it without breaking the demo.
   ============================================================ */

import { useState } from "react";
import { CornerDownRight, FlaskConical, Plus, RotateCcw, Search, Trash2 } from "lucide-react";

const SEED = ["Kwame", "Ama", "Kofi", "Akosua", "Yaw", "Efua", "Kojo", "Abena"];
const CAPACITY = 12;

let opSeq = 0;
const makeEntry = (label, cost, detail) => ({
  id: `${Date.now()}-${(opSeq += 1)}`,
  label,
  cost,
  detail,
  time: new Date().toLocaleTimeString("en-GB", { hour12: false }),
});

export default function Lab() {
  const [arr, setArr] = useState(SEED);
  const [value, setValue] = useState("");
  const [index, setIndex] = useState("");
  const [mark, setMark] = useState(null);
  const [log, setLog] = useState([
    makeEntry("array seeded", "O(n)", `8 names written into slots 0 to 7, one after another.`),
  ]);

  const last = log[0];

  function push(label, cost, detail) {
    setLog((prev) => [makeEntry(label, cost, detail), ...prev].slice(0, 14));
  }

  function badIndex(max) {
    const i = Number(index);
    if (index === "" || !Number.isInteger(i) || i < 0 || i > max) {
      setMark(null);
      push(`arr[${index === "" ? "?" : index}]`, "rejected", `Index must be a whole number from 0 to ${max}.`);
      return true;
    }
    return false;
  }

  function read() {
    if (badIndex(arr.length - 1)) return;
    const i = Number(index);
    setMark({ index: i, type: "read", token: Date.now() });
    push(`read arr[${i}]`, "O(1)", `One jump to slot ${i} and back with "${arr[i]}". No other slot was touched.`);
  }

  function append() {
    if (arr.length >= CAPACITY) {
      push("append", "full", `The demo array is capped at ${CAPACITY} slots.`);
      return;
    }
    const v = value.trim() || `Item ${arr.length + 1}`;
    const next = arr.concat([v]);
    setArr(next);
    setMark({ index: next.length - 1, type: "append", token: Date.now() });
    push(`append "${v}"`, "O(1)", `Written at index ${next.length - 1}. Nothing moved, no gap was opened.`);
    setValue("");
  }

  function insert() {
    if (arr.length >= CAPACITY) {
      push("insert", "full", `The demo array is capped at ${CAPACITY} slots.`);
      return;
    }
    const i = index === "" ? arr.length : Number(index);
    if (index !== "" && badIndex(arr.length)) return;

    const v = value.trim() || `Item ${arr.length + 1}`;
    const next = arr.slice();
    next.splice(i, 0, v);
    const shifted = arr.length - i;

    setArr(next);
    setMark({ index: i, type: "insert", token: Date.now() });
    push(
      `insert "${v}" at ${i}`,
      "O(n)",
      shifted === 0
        ? `Placed at the end — the cheapest insert, because nothing had to move.`
        : `${shifted} element(s) shifted one slot right to open a gap at ${i}. That shifting is the O(n) cost.`,
    );
    setValue("");
  }

  function remove() {
    if (badIndex(arr.length - 1)) return;
    const i = Number(index);
    const next = arr.slice();
    const [removed] = next.splice(i, 1);
    const shifted = arr.length - i - 1;

    setArr(next);
    setMark({ index: Math.min(i, next.length - 1), type: "delete", token: Date.now() });
    push(
      `delete arr[${i}]`,
      "O(n)",
      shifted === 0
        ? `Removed "${removed}" from the end — nothing had to move.`
        : `Removed "${removed}". ${shifted} element(s) shifted one slot left to close the gap. That shifting is the O(n) cost.`,
    );
  }

  function search() {
    const q = value.trim().toLowerCase();
    if (!q) {
      push("search", "rejected", "Type a name first, then search.");
      return;
    }
    let found = -1;
    let comparisons = 0;
    for (let i = 0; i < arr.length; i++) {
      comparisons += 1;
      if (arr[i].toLowerCase().includes(q)) {
        found = i;
        break;
      }
    }
    setMark(found >= 0 ? { index: found, type: "search", token: Date.now() } : null);
    push(
      `search "${value.trim()}"`,
      "O(n)",
      found >= 0
        ? `Found at slot ${found} after ${comparisons} comparison(s). Slots 0 to ${found} were read in order.`
        : `Scanned all ${arr.length} slots, ${comparisons} comparisons, no match.`,
    );
  }

  function reset() {
    setArr(SEED);
    setValue("");
    setIndex("");
    setMark(null);
    setLog([makeEntry("array reset", "O(n)", "8 names rewritten into slots 0 to 7.")]);
  }

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">Array Lab</h2>
          <p className="mt-1 text-sm text-gray-500">
            A separate array, so you can break it. Every button reports what it actually cost.
          </p>
        </div>
        <button
          onClick={reset}
          className="flex items-center gap-2 rounded-xl border border-gray-200 bg-white px-3.5 py-2 text-sm font-medium text-gray-700 transition hover:bg-gray-50"
        >
          <RotateCcw className="h-4 w-4" />
          Reset array
        </button>
      </div>

      {/* the array */}
      <section className="rounded-2xl border border-gray-200 bg-white p-5 shadow-sm">
        <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <FlaskConical className="h-4 w-4 text-brand-600" />
            <h3 className="text-sm font-bold text-gray-900">arr[]</h3>
            <span className="rounded-full bg-gray-100 px-2 py-0.5 font-mono text-[10px] font-bold text-gray-600">
              length = {arr.length} / {CAPACITY}
            </span>
          </div>
          <span className="font-mono text-[11px] text-gray-400">
            contiguous slots · index starts at 0
          </span>
        </div>

        <div className="scroll-thin -mx-1 flex gap-2 overflow-x-auto px-1 pb-3">
          {arr.map((item, i) => {
            const active = mark && mark.index === i;
            return (
              <div
                key={i}
                className={`w-[88px] shrink-0 rounded-xl border px-2 py-3 text-center transition-all duration-300 ${
                  active
                    ? "border-brand-500 bg-brand-50 ring-2 ring-brand-500 ring-offset-1"
                    : "border-gray-200 bg-white"
                }`}
              >
                <div className="font-mono text-[10px] text-gray-400">[{i}]</div>
                <div className="mt-1 truncate text-xs font-semibold text-gray-800">{item}</div>
              </div>
            );
          })}

          {arr.length === 0 && (
            <div className="rounded-xl border border-dashed border-gray-200 px-6 py-5 text-xs text-gray-400">
              empty array
            </div>
          )}
        </div>

        <div className="flex flex-wrap items-center gap-x-4 gap-y-1 text-[11px] text-gray-500">
          <span>
            slots 0 &rarr; {Math.max(arr.length - 1, 0)}
          </span>
          <span className="text-gray-300">|</span>
          <span>
            last operation:{" "}
            <span className="font-mono font-semibold text-brand-700">{last.label}</span>
          </span>
          <span
            className={`rounded-md px-1.5 py-0.5 font-mono text-[10px] font-bold ${
              last.cost === "O(1)"
                ? "bg-brand-100 text-brand-700"
                : last.cost === "O(n)"
                  ? "bg-amber-100 text-amber-700"
                  : "bg-red-100 text-red-700"
            }`}
          >
            {last.cost}
          </span>
        </div>
      </section>

      <div className="grid gap-5 md:grid-cols-3">
        {/* controls */}
        <section className="rounded-2xl border border-gray-200 bg-white p-5 shadow-sm">
          <h3 className="mb-3 text-sm font-bold text-gray-900">Operations</h3>

          <div className="space-y-2.5">
            <div>
              <label className="mb-1 block text-[11px] font-semibold text-gray-500">Value</label>
              <input
                value={value}
                onChange={(e) => setValue(e.target.value)}
                placeholder="e.g. Selina"
                className="w-full rounded-lg border border-gray-200 px-3 py-2 text-sm outline-none focus:border-brand-500 focus:ring-2 focus:ring-brand-100"
              />
            </div>
            <div>
              <label className="mb-1 block text-[11px] font-semibold text-gray-500">
                Index
              </label>
              <input
                value={index}
                onChange={(e) => setIndex(e.target.value)}
                placeholder={`0 to ${arr.length - 1}`}
                inputMode="numeric"
                className="w-full rounded-lg border border-gray-200 px-3 py-2 text-sm outline-none focus:border-brand-500 focus:ring-2 focus:ring-brand-100"
              />
            </div>

            <div className="grid gap-2 pt-1">
              <button
                onClick={read}
                className="flex items-center justify-between rounded-lg border border-gray-200 px-3 py-2 text-sm font-medium text-gray-800 transition hover:bg-gray-50"
              >
                <span className="flex items-center gap-2">
                  <CornerDownRight className="h-4 w-4 text-brand-600" />
                  Read arr[i]
                </span>
                <span className="font-mono text-[10px] font-bold text-brand-700">O(1)</span>
              </button>

              <button
                onClick={append}
                className="flex items-center justify-between rounded-lg border border-gray-200 px-3 py-2 text-sm font-medium text-gray-800 transition hover:bg-gray-50"
              >
                <span className="flex items-center gap-2">
                  <Plus className="h-4 w-4 text-brand-600" />
                  Append to end
                </span>
                <span className="font-mono text-[10px] font-bold text-brand-700">O(1)</span>
              </button>

              <button
                onClick={insert}
                className="flex items-center justify-between rounded-lg border border-gray-200 px-3 py-2 text-sm font-medium text-gray-800 transition hover:bg-gray-50"
              >
                <span className="flex items-center gap-2">
                  <Plus className="h-4 w-4 text-amber-600" />
                  Insert at index
                </span>
                <span className="font-mono text-[10px] font-bold text-amber-700">O(n)</span>
              </button>

              <button
                onClick={remove}
                className="flex items-center justify-between rounded-lg border border-gray-200 px-3 py-2 text-sm font-medium text-gray-800 transition hover:bg-gray-50"
              >
                <span className="flex items-center gap-2">
                  <Trash2 className="h-4 w-4 text-amber-600" />
                  Delete at index
                </span>
                <span className="font-mono text-[10px] font-bold text-amber-700">O(n)</span>
              </button>

              <button
                onClick={search}
                className="flex items-center justify-between rounded-lg border border-gray-200 px-3 py-2 text-sm font-medium text-gray-800 transition hover:bg-gray-50"
              >
                <span className="flex items-center gap-2">
                  <Search className="h-4 w-4 text-amber-600" />
                  Search by value
                </span>
                <span className="font-mono text-[10px] font-bold text-amber-700">O(n)</span>
              </button>
            </div>

            <p className="pt-1 text-[10px] leading-relaxed text-gray-400">
              Leave the index blank when inserting to place the value at the end.
            </p>
          </div>
        </section>

        {/* what just happened */}
        <section className="rounded-2xl border border-gray-200 bg-white p-5 shadow-sm md:col-span-2">
          <div className="mb-3 flex items-center justify-between">
            <h3 className="text-sm font-bold text-gray-900">What just happened</h3>
            <span className="text-[11px] text-gray-400">newest first</span>
          </div>

          <div className="scroll-thin max-h-[420px] space-y-2 overflow-y-auto pr-1">
            {log.map((entry) => (
              <div
                key={entry.id}
                className="anim-rise rounded-xl border border-gray-100 bg-gray-50/70 px-3 py-2.5"
              >
                <div className="flex flex-wrap items-center gap-2">
                  <span className="font-mono text-[10px] text-gray-400">{entry.time}</span>
                  <span className="font-mono text-xs font-semibold text-gray-800">
                    {entry.label}
                  </span>
                  <span
                    className={`ml-auto rounded-md px-1.5 py-0.5 font-mono text-[10px] font-bold ${
                      entry.cost === "O(1)"
                        ? "bg-brand-100 text-brand-700"
                        : entry.cost === "O(n)"
                          ? "bg-amber-100 text-amber-700"
                          : "bg-red-100 text-red-700"
                    }`}
                  >
                    {entry.cost}
                  </span>
                </div>
                <p className="mt-1 text-[11px] leading-snug text-gray-500">{entry.detail}</p>
              </div>
            ))}
          </div>
        </section>
      </div>

      {/* the three stories */}
      <section className="rounded-2xl border border-gray-200 bg-white p-5 shadow-sm">
        <h3 className="mb-3 text-sm font-bold text-gray-900">The three answers to remember</h3>
        <div className="grid gap-3 text-xs text-gray-600 sm:grid-cols-3">
          <div className="rounded-xl bg-gray-50 p-3">
            <p className="mb-1 font-semibold text-gray-800">Read: one jump</p>
            <p>
              The array knows where slot <span className="font-mono">i</span> begins, so{" "}
              <span className="font-mono">arr[i]</span> is a single address calculation. No
              comparing, no walking.
            </p>
          </div>
          <div className="rounded-xl bg-gray-50 p-3">
            <p className="mb-1 font-semibold text-gray-800">Insert / delete: shifting</p>
            <p>
              Slots are fixed and adjacent. Opening or closing a gap forces every element behind
              it to move one place &mdash; that is the O(n).
            </p>
          </div>
          <div className="rounded-xl bg-gray-50 p-3">
            <p className="mb-1 font-semibold text-gray-800">Search: walking</p>
            <p>
              An unsorted array has no shortcut to a value, so it checks slot 0, then 1, then
              2, until it finds it or runs out.
            </p>
          </div>
        </div>
      </section>
    </div>
  );
}
