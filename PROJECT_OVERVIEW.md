# MediTrack — Project Overview

**Assignment:** implement a real-world system using an **array** as the data structure.
**Group range:** 13–18 → **Array**
**Project:** a hospital management system where every record lives in an array.

---

## 1. The one-sentence pitch

> MediTrack is a hospital management system built entirely on arrays — patient records,
> the appointment line, the ward beds and the consultation rooms are all arrays, and the
> app shows the real cost of reading, adding, inserting, deleting and searching them.

Say that once at the start and once at the end. Everything else is evidence for it.

---

## 2. Why an array, in plain words

An array is a block of **consecutive slots** in memory, numbered from 0.

- Because the slots are consecutive, the computer can calculate exactly where slot `i`
  starts. That is why `arr[i]` is instant — **O(1)**.
- Because the slots are fixed and adjacent, opening a gap in the middle means every
  element after it must move one place right. That is why insert and delete are **O(n)**.
- Because there is no ordering by value, finding something by name means checking slot 0,
  then 1, then 2… That is why search is **O(n)**.

Those three sentences are the entire theory section. Everything in the app demonstrates
one of them.

---

## 3. The four arrays in the app

| Array | What it holds | Size | Where it appears |
|---|---|---|---|
| `patients[]` | every patient record | 24 (grows) | Dashboard strip, Patients page, Lab |
| `queue.items[]` | the appointment line, circular | 12 fixed | Appointments page, Dashboard stat |
| `beds[row][col]` | ward beds, 2D | 4 wards × 6 beds | Dashboard ward grids |
| `rooms[]` | the 3 consultation rooms | 3 fixed | Dashboard room cards |

**Why four arrays instead of one list?** Each one answers a different question: who exists
(`patients`), who is next (`queue`), where is there space (`beds`), who is busy (`rooms`).

---

## 4. What each page does

### 4.1 Dashboard — "where the data lives"

**What you see**
- Four stat cards: Records, Waiting, In Session, Beds Used.
- A horizontal strip of 24 cells labelled `[0]`, `[1]`, `[2]`… — this is the actual
  `patients[]` array, one cell per slot. Green = in the queue, amber = in a room.
- Three consultation room cards with a live progress bar.
- Four ward grids of six bed cells each, labelled A1–A6 … D1–D6.
- An **Automation log** where every entry carries its cost (`O(1)` / `O(n)`).
- A **cost table** listing each operation and its complexity.

**What to click**
- **Step** — run exactly one autopilot cycle, so you can narrate it.
- **Autopilot** — run a cycle every 2.5 s and stand back.
- **Reset** (circular arrow) — restore the seeded data.

**How it is implemented in JS**

The stats are counts over the arrays:

```js
const waiting   = state.queue.count;
const inSession = state.rooms.filter(r => r.status === 'IN_SESSION');
const bedsUsed  = state.beds.flat().filter(b => b.regNo !== null).length;
```

The strip is a direct index render — the `i` in `patients.map((p, i) => …)` **is** the
array index, so the label `[i]` is not decoration, it is the real slot number:

```jsx
{state.patients.map((p, i) => (
  <div key={p.regNo}>
    <div>[{i}]</div>
    <div>{p.name.split(' ')[0]}</div>
  </div>
))}
```

The ward grid is a nested map over the 2D array:

```jsx
state.beds.map((row, r) =>
  row.map((bed, c) => <div key={bed.code}>…</div>)
)
```

**One line to say:** *"This strip is not a table — it is the array itself, and the number
in the corner of each cell is its index."*

---

### 4.2 Patients — "the cost of knowing the slot"

**What you see**
- A search box that counts **comparisons** as it types.
- A table with a **Slot** column `[0]`, `[1]`… and a **Record** column (1001, 1002…).
- A **Direct access** panel that appears when you click a row.
- A **Register a patient** form.

**What to click**
1. Search `ama` → badge shows **24 comparisons · O(n)**.
2. Clear, then click any row → panel shows `const p = patients[7];` and **O(1)**.
3. Press **Append to patients[]** → toast says *pushed at patients[24] — O(1)*.
4. Press the trash icon on a middle row → toast says *22 record(s) shifted left — O(n)*.

**How it is implemented in JS**

Read one slot — no loop anywhere:

```js
export function getPatientAt(patients, index) {
  if (index < 0 || index >= patients.length) return null;
  return patients[index];          // O(1)
}
```

Search — a loop that counts its work:

```js
export function linearSearch(patients, query) {
  const q = query.trim().toLowerCase();
  const indices = [];
  let comparisons = 0;
  for (let i = 0; i < patients.length; i++) {
    comparisons += 1;
    const p = patients[i];
    if (String(p.regNo).includes(q) || p.name.toLowerCase().includes(q) || …)
      indices.push(i);
  }
  return { indices, comparisons, scanned: patients.length };   // O(n)
}
```

Append — write past the last used slot:

```js
export function addPatient(patients, data, nextRegNo) {
  const patient = { regNo: nextRegNo, name: data.name.trim(), … };
  const next = patients.concat([patient]);   // O(1)
  return { patients: next, patient, index: next.length - 1 };
}
```

Archive — remove the hole and close it:

```js
export function archivePatient(patients, index) {
  const next = patients.slice();
  const [removed] = next.splice(index, 1);   // everything after `index` moves left
  return { patients: next, removed, shifted: patients.length - index - 1 };  // O(n)
}
```

**The two numbers that make the point:** 24 comparisons to find a name, 0 comparisons to
read slot 7. Same record, different question.

**Why `regNo` and `index` are different things:** `regNo` (1001…) is permanent and never
reused. The index is the live position, and it changes when someone is archived. That is
exactly how real record systems behave.

---

### 4.3 Appointments — "a queue that never shifts"

**What you see**
- A booking form (patient, reason, doctor). The reason sets the triage severity.
- The physical ring: 12 slots labelled `[0]`–`[11]`, with `front` and `rear` markers
  drawn on the actual slots.
- `front = 0 · rear = 8 · count = 8 / 12` under the title.
- The logical order table, read front → rear.
- Buttons: **Enqueue at rear · O(1)**, **Insert by severity · O(n)**, **Call next**.

**What to click**
1. **Enqueue at rear** → watch `rear` move one slot right; nothing else moves.
2. Click it until the ring is full → `rear` wraps from slot 11 back to slot 0. *"That's the `%`."*
3. Choose **Chest pain** (severity 1), press **Insert by severity** → toast reports how many
   tickets were displaced.
4. **Call next** → front advances, a room becomes busy, queue count drops by one.

**How it is implemented in JS**

The queue is one array plus two integers:

```js
export function createQueue(capacity = 12) {
  return { items: new Array(capacity).fill(null), front: 0, rear: 0, count: 0, capacity };
}
```

Add at the rear, then wrap:

```js
export function enqueue(queue, ticket) {
  const items = queue.items.slice();
  items[queue.rear] = ticket;
  return {
    queue: { ...queue, items, rear: (queue.rear + 1) % queue.capacity, count: queue.count + 1 },
    ok: true,
  };                                        // O(1)
}
```

Remove at the front, then wrap:

```js
export function dequeue(queue) {
  const items = queue.items.slice();
  const ticket = items[queue.front];
  items[queue.front] = null;
  return {
    queue: { ...queue, items, front: (queue.front + 1) % queue.capacity, count: queue.count - 1 },
    ticket,
  };                                        // O(1)
}
```

Read the ring in logical order (needed for display):

```js
export function queueTickets(queue) {
  const out = [];
  for (let i = 0; i < queue.count; i++)
    out.push(queue.items[(queue.front + i) % queue.capacity]);
  return out;
}
```

Emergency insert — the one deliberate O(n):

```js
export function insertBySeverity(queue, ticket) {
  const ordered = queueTickets(queue);
  let at = ordered.findIndex(t => t.severity > ticket.severity);
  if (at === -1) at = ordered.length;
  const merged = [...ordered.slice(0, at), ticket, ...ordered.slice(at)];
  // rewrite the ring from `front`, shifting everyone after `at` by one slot
}
```

**Why not just a stack of tickets sorted with `.sort()`?** Sorting is O(n log n) and would
have to happen on every booking. Inserting in the right place once is O(n), and only when
an emergency actually arrives.

---

### 4.4 Array Lab — "break it and watch the cost"

**What you see**
- A separate 8-name array (`Kwame, Ama, Kofi …`) capped at 12 slots.
- Value + Index inputs, and five buttons with their costs printed on them.
- A **What just happened** log that states the cost in words.

**What to click (the strongest 60 seconds of the demo)**
1. Index `6` → **Read arr[i]** → one cell lights up, log: *"One jump to slot 6… no other
   slot was touched."*
2. Value `Selina`, index `1` → **Insert at index** → log: *"7 element(s) shifted one slot
   right to open a gap at 1."*
3. Index `0` → **Delete at index** → log: *"9 element(s) shifted one slot left to close
   the gap."*
4. Value `Kojo` → **Search by value** → log: *"Found at slot 6 after 7 comparison(s)."*

**How it is implemented in JS**

```js
// read — O(1)
setMark({ index: i, type: 'read' });
log(`read arr[${i}]`, 'O(1)', `One jump to slot ${i}…`);

// insert — O(n), shifts counted and reported
const next = arr.slice();
next.splice(i, 0, v);
const shifted = arr.length - i;

// delete — O(n)
const next = arr.slice();
const [removed] = next.splice(i, 1);
const shifted = arr.length - i - 1;

// search — O(n), comparisons counted
for (let i = 0; i < arr.length; i++) { comparisons++; if (arr[i] === q) { found = i; break; } }
```

**Why this page exists:** the hospital pages *describe* the cost. This page **charges** it.
An examiner can type any index and the app either jumps straight there or tells them how
many elements had to move.

---

## 5. Autopilot — what happens every 2.5 seconds

`runCycle(state)` in `hospital.js` returns a brand-new state. It never edits the old one.

1. For each room with a patient: `progress += 34`.
2. At 100%: move the ticket to `served[]`, free the room.
3. If that case was **Emergency** (severity 1): scan `beds` for the first empty cell and
   admit the patient → `beds[r][c]` write.
4. For each idle room with people waiting: `dequeue` the front ticket → room busy.
5. Age every occupied bed by one tick; at 5 ticks, clear the cell.
6. Prepend the new events to the log, cap it at 30.

```js
for (const room of rooms) {
  if (room.status !== 'IN_SESSION') continue;
  room.progress = Math.min(100, room.progress + 34);
  if (room.progress < 100) continue;
  // discharge, maybe admit to a free bed
}
for (const room of rooms) {
  if (room.status !== 'IDLE' || queue.count === 0) continue;
  const res = dequeue(queue);
  queue = res.queue;
  room.ticket = res.ticket;
  room.status = 'IN_SESSION';
}
```

**Why it matters for the presentation:** it proves the arrays are live. You talk, the
hospital runs itself, and every action prints its own complexity.

---

## 6. How state flows (the React part, in one paragraph)

There is **one** state object in `src/App.jsx`, created by `createInitialState()`. Pages
never change it directly — they call actions (`registerPatient`, `archive`, `book`,
`callNext`, `step`). Each action calls a pure function in `hospital.js`, receives a new
state, and hands it to React with `setState`. React re-renders every page from that one
object. The autopilot is just a `setInterval` doing the same thing every 2.5 seconds.

```
hospital.js  (pure functions: array in → new array out)
     ↑
App.jsx      (one state object + 6 actions)
     ↑
pages/       (read state, call actions)
```

That separation is why `hospital.js` has **zero React imports** — you can open it and read
the data structures on their own.

---

## 7. File map

| File | Lines (approx.) | What it is |
|---|---|---|
| `index.html` | 16 | entry page, fonts, `<div id="root">` |
| `src/main.jsx` | 17 | mounts React, wraps the app in the router |
| `src/index.css` | 67 | Tailwind + design tokens + animations |
| `src/hospital.js` | 523 | **the engine** — all arrays, no React |
| `src/App.jsx` | 202 | shell, state, actions, autopilot timer, toasts |
| `src/pages/Dashboard.jsx` | 367 | stats, array strip, rooms, wards, log |
| `src/pages/Patients.jsx` | 294 | record table, search, append, archive |
| `src/pages/Appointments.jsx` | 308 | booking form, circular ring, logical order |
| `src/pages/Lab.jsx` | 382 | sandbox array with counted operations |

Run it with `npm run dev`. Build it with `npm run build`.

---

## 8. Complexity table (memorise this)

| Operation | Code | Cost | Why |
|---|---|---|---|
| Read by index | `patients[i]` | **O(1)** | address = start + i × size |
| Append | `patients.push(p)` | **O(1)** | write past the last slot |
| Insert at `i` | `splice(i, 0, x)` | **O(n)** | shift everything after `i` right |
| Delete at `i` | `splice(i, 1)` | **O(n)** | shift everything after `i` left |
| Search by value | loop | **O(n)** | no shortcut without sorting |
| Enqueue | `items[rear] = x` | **O(1)** | one write + `%` |
| Dequeue | `x = items[front]` | **O(1)** | one read + `%` |
| Priority insert | rebuild ring | **O(n)** | shift the lower-priority tickets |
| Read a bed | `beds[r][c]` | **O(1)** | row × width + column |
| Find a free bed | scan grid | **O(R×C)** = 24 | worst case, every cell |

---

## 9. Suggested slide outline

**Slide 1 — Title**
MediTrack: a hospital management system built on arrays. Group 13–18.

**Slide 2 — The assignment**
One real-world system, one data structure: the array. Everything you see is an array.

**Slide 3 — What an array is**
Consecutive slots, numbered from 0. Index arithmetic → O(1) read. Fixed adjacency →
O(n) insert/delete. No value order → O(n) search.

**Slide 4 — The system**
Four arrays: `patients[]`, `queue.items[]`, `beds[row][col]`, `rooms[]`. Screenshot of the
Dashboard.

**Slide 5 — O(1): knowing the slot**
Screenshot of the Patients page: 24 comparisons vs. clicking slot 7 → 0 comparisons.
Code: `return patients[index];`

**Slide 6 — O(n): shifting**
Screenshot of the Array Lab after a delete: "9 elements shifted left".
Code: `next.splice(i, 1);`

**Slide 7 — The circular queue**
Screenshot of the ring with front/rear markers. `(front + 1) % 12`. Why it avoids the
shift that a plain array queue would need.

**Slide 8 — Live automation**
Screenshot of the Dashboard mid-autopilot. One tick: discharge → dequeue → admit.
Every log line shows its cost.

**Slide 9 — Complexity summary**
The table from section 8.

**Slide 10 — Honest limitations**
No sorting, no binary search, no persistence, no undo (that's the Stack group). Why we
chose the array anyway: storage, ordering, and reports.

---

## 10. Questions you will be asked

**"Why not an object or a Map for patients?"**
An array keeps insertion order for free, which is exactly what a records list and a report
need. A Map would give faster lookup by key, but then listing and pagination become the
awkward part. We use the array and show its trade-off honestly.

**"Search is slow — why not hash it?"**
Correct, and that was the first version. Hashing is an **index built on top of** the array.
This assignment is the array itself, so we show the honest O(n) and explain what would fix
it.

**"Why is `enqueue` O(1) when your code calls `.slice()`?"**
Because the queue's capacity is a fixed 12 slots, the copy is a constant amount of work.
The operation that grows with the number of waiting patients is the priority insert, and
that is the one we show as O(n).

**"Is a JavaScript array really an array?"**
The language exposes dynamic arrays over contiguous storage; `push`, `splice` and indexing
map onto the same memory operations we are demonstrating. We are presenting the abstract
array, not the JS engine's internals.

**"Where is the array in this screenshot?"**
Point at the strip on the Dashboard, the Slot column on Patients, or `beds[4][6]` on the
wards. Every screen has a visible one.

---

## 11. 90-second demo script

1. **Dashboard** — "Four arrays run this hospital. This strip is `patients[]`; the number
   in each cell is its index."
2. **Patients** — search `ama` → "24 comparisons, O(n)." Click a row → "0 comparisons,
   O(1). Same record; the difference is whether you know the slot."
3. **Array Lab** — delete index 0 → "Nine records physically moved left. That is the O(n)
   we keep talking about."
4. **Appointments** — press **Call next** → "front advances and wraps with `%`; nobody
   shifted."
5. **Dashboard** — press **Autopilot** → "Now it runs itself, and logs the cost of every
   move."
