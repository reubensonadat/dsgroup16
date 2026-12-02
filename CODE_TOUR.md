# Code Tour — one file at a time

For the individual part: if you are asked "open the code and explain it", you only need
nine files. Learn the **one sentence** for each, then the one line of code you would point
at.

The whole project is three layers:

```
index.html                the page the browser loads
   │
src/main.jsx              starts React and the router
   │
src/App.jsx               holds ALL the state, plus the 6 actions
   │  ├── pages/Dashboard.jsx      reads state
   │  ├── pages/Patients.jsx       reads state, calls actions
   │  ├── pages/Appointments.jsx   reads state, calls actions
   │  └── pages/Lab.jsx            has its own small array
   │
src/hospital.js           the data structures — no React at all
src/index.css             Tailwind + fonts + animations
```

Rule of thumb: **pages only display; `App.jsx` decides; `hospital.js` calculates.**
If anyone asks "where is the logic?", the answer is `hospital.js`.

---

## 1. `index.html` — the single page

**One sentence:** the only real HTML file in the project; everything else is drawn into
its empty `<div id="root">`.

What is in it:

- `<div id="root"></div>` — React's mounting point.
- `<script type="module" src="/src/main.jsx"></script>` — loads the app.
- The Google Fonts link for Space Grotesk.

The line to point at:

```html
<div id="root"></div>
<script type="module" src="/src/main.jsx"></script>
```

**If asked "where are the other HTML pages?"** There aren't any. It is a single-page
application: one HTML file, and React swaps the content. That is why the URL has a `#/`.

---

## 2. `src/main.jsx` — the entry point (17 lines)

**One sentence:** it connects React to the page and wraps the app in the router.

```jsx
createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <HashRouter>
      <App />
    </HashRouter>
  </React.StrictMode>,
);
```

Three things to be able to name:

- `createRoot` — takes over the `<div id="root">`.
- `<HashRouter>` — makes navigation work from `#/patients` without a server rewrite.
- `<App />` — the single top-level component.

**If asked "why HashRouter and not BrowserRouter?"** Because a hash route needs no server
configuration. You can host it on GitHub Pages or any static host and refresh without a
404.

---

## 3. `src/App.jsx` — the shell and the only state (202 lines)

**One sentence:** it owns the whole hospital in one state object, defines the six actions
that change it, runs the autopilot timer, and draws the top navigation.

This is the most important file for the React side. Inside:

| Part | What it does |
|---|---|
| `const [state, setState] = useState(createInitialState)` | the one state object |
| `actions.step / reset / registerPatient / archive / book / callNext` | the six things a user can do |
| `useEffect` + `setInterval` | the autopilot tick |
| `NAV` array + `<NavLink>` | the four tabs |
| `<Routes>` | which page shows for which URL |
| the toast block | the green/amber message at the bottom |

The line to point at:

```jsx
registerPatient(data) {
  const result = addPatient(state.patients, data, state.nextRegNo);
  setState({ ...state, patients: result.patients, nextRegNo: state.nextRegNo + 1 });
}
```

Read it aloud as: *"take the current array, hand it to `addPatient`, get a new array back,
put it in state, and React redraws every page."*

**If asked "what is `useState`?"** A React hook that gives a value and a setter. When the
setter is called with a new value, React re-renders the components that read it.

**If asked "why spread `...state`?"** So we create a new object instead of editing the old
one. React only notices changes when the reference is new.

**Trap to avoid:** do not say the pages hold the data. They don't. All four read the same
object from `App.jsx`.

---

## 4. `src/hospital.js` — the engine, 523 lines, zero imports (the star of the show)

**One sentence:** this is the data-structure layer — four arrays and the functions that
operate on them, written in plain JavaScript with no React in it.

Open this file first if the examiner asks about the array. It is organised in labelled
sections:

| Section | Exports | Job |
|---|---|---|
| 1. Patients | `getPatientAt`, `addPatient`, `archivePatient`, `linearSearch` | the record array |
| 2. Queue | `createQueue`, `queueTickets`, `enqueue`, `dequeue`, `insertBySeverity` | the circular line |
| 3. Beds | `createBeds`, `findFreeBed`, `occupyBed` | the 2D grid |
| 4. Rooms | `createRooms` | the three consultation rooms |
| — | `createInitialState` | builds the seeded hospital |
| — | `runCycle` | one autopilot tick |
| — | `bookAppointment`, `callNextPatient` | user actions that touch the queue |

The four lines to know by heart:

```js
return patients[index];                                  // O(1)  read
patients.concat([patient]);                              // O(1)  append
next.splice(index, 1);                                   // O(n)  delete + shift
for (let i = 0; i < patients.length; i++) { … }          // O(n)  search
```

And the queue's two integers:

```js
items[queue.rear] = ticket;                              // write at rear
rear = (rear + 1) % capacity;                            // wrap
ticket = items[queue.front];                             // read at front
front = (front + 1) % capacity;                          // wrap
```

**If asked "show me the array":** open section 1. `patients` is a real JS array holding 24
objects. `patients[0]` is the first record, `patients[23]` the last.

**If asked "what is `%` doing?"** Modulo. When `rear` reaches 12 it becomes 0, so the ring
reuses the slots at the front instead of growing forever.

**If asked "why is there no React here?"** Because data structures do not depend on a UI.
Keeping them separate means this file could run in Node with no browser, and it can be read
without knowing React. That is a design choice worth saying out loud.

---

## 5. `src/pages/Dashboard.jsx` — 367 lines

**One sentence:** the overview page — it shows all four arrays at once and controls the
autopilot.

What it renders:

- **Stat cards** — counts computed from the arrays:
  `state.beds.flat().filter(b => b.regNo !== null).length`.
- **The array strip** — `state.patients.map((p, i) => …)`, where `i` is the real index and
  each cell prints `[{i}]`.
- **Room cards** — `state.rooms.map(...)`, with a progress bar from `room.progress`.
- **Ward grids** — `state.beds.map(row => row.map(bed => …))`, the 2D array.
- **Event log** — `state.log`, newest first, each entry with its `cost` badge.

Line to point at (the strip):

```jsx
{state.patients.map((p, i) => (
  <div>[{i}] {p.name.split(" ")[0]}</div>
))}
```

**If asked "is that a table?"** No. It is the array rendered in slot order; the number in
the corner is the index, not a row number.

**If asked "how does the autopilot start?"** In `App.jsx`, not here. This page only flips a
boolean with `setAuto(!auto)`.

---

## 6. `src/pages/Patients.jsx` — 294 lines

**One sentence:** the record management page — search, read one slot, append, archive.

What it does, in order of importance:

1. **Search** — calls `linearSearch(state.patients, query)` and shows
   `result.comparisons` next to the box.
2. **Direct access** — reads `getPatientAt(state.patients, selected)` when a row is clicked.
3. **Append** — the form calls `actions.registerPatient(form)`.
4. **Archive** — the trash button calls `actions.archive(index)`.

Line to point at:

```jsx
const result = useMemo(
  () => (query.trim() ? linearSearch(state.patients, query) : null),
  [state.patients, query],
);
```

Then: *"`linearSearch` returns the matching indices **and** the number of comparisons it
made, which is what the badge shows."*

**If asked "why do you show the comparison count?"** Because O(n) is invisible otherwise.
The count turns a theoretical cost into a number on screen.

**If asked about `useMemo`:** it stops the search from re-running on every unrelated
re-render. It only recalculates when `state.patients` or `query` changes.

---

## 7. `src/pages/Appointments.jsx` — 308 lines

**One sentence:** the queue page — it draws the physical ring, books tickets, and calls the
next patient.

What it renders:

- **Booking form** — patient, reason (which sets severity), doctor.
- **The ring** — `queue.items.map(...)` showing all 12 physical slots, with `front` and
  `rear` labels placed by comparing `i` to `queue.front` / `queue.rear`.
- **Logical order** — `queueTickets(queue)` reads the ring from front to rear, wrapping.
- **Three buttons** — enqueue (O(1)), insert by severity (O(n)), call next.

Line to point at:

```jsx
{queue.items.map((ticket, i) => {
  const isFront = queue.count > 0 && i === queue.front;
  const isRear = i === queue.rear;
  …
})}
```

**If asked "why does an empty slot say rear?"** Because `rear` is the slot the **next**
ticket will be written into. It points at free space, not at the last ticket.

**If asked "what happens when the queue is full?"** `enqueue` returns `ok: false` and the
UI shows a warning toast instead of writing past the array.

---

## 8. `src/pages/Lab.jsx` — 382 lines

**One sentence:** a sandbox with its own small array, where every operation reports what it
cost and how many elements moved.

It imports **nothing from the hospital** — that is the point. It has its own `arr` state:

```jsx
const [arr, setArr] = useState(SEED);   // 8 names
```

The five handlers: `read`, `append`, `insert`, `remove`, `search`. Each one updates `mark`
(which cell to highlight) and pushes an entry into `log`.

Line to point at:

```jsx
const shifted = arr.length - i - 1;
next.splice(i, 1);
log(`delete arr[${i}]`, "O(n)", `${shifted} element(s) shifted left…`);
```

**If asked "is this part of the hospital?"** No, and say so. It is a demonstration tool: a
separate array so an examiner can break it without damaging the demo. The hospital is the
real-world system.

---

## 9. `src/index.css` — 67 lines

**One sentence:** the global stylesheet — Tailwind's three directives, the page font, and
four small animations.

```css
@tailwind base;
@tailwind components;
@tailwind utilities;
```

- `@tailwind` lines pull in all the utility classes used in the JSX.
- `body` sets the background and Space Grotesk.
- `anim-rise`, `anim-toast`, `anim-glow`, `anim-flash` are the keyframes.

**If asked "what is Tailwind?"** A CSS framework where you style by composing class names
in the markup (`rounded-xl border p-5`) instead of writing separate CSS rules.

---

## The trace question: "what happens when I press Archive?"

This is the most likely individual question, because it cuts across every layer. Memorise
this six-step answer:

1. **Click** the trash button in `pages/Patients.jsx`.
2. It calls `actions.archive(index)` — `actions` came from `App.jsx` as a prop.
3. `App.jsx` calls `archivePatient(state.patients, index)` from `hospital.js`.
4. `hospital.js` copies the array, runs `splice(index, 1)`, and returns the new array plus
   how many records shifted.
5. `App.jsx` puts the new array into state with `setState`.
6. React re-renders the table, the Dashboard stat, and the array strip — all from the same
   state — and a toast reports the O(n) shift.

Same shape for **every** button in the app. Learn it once, answer it for any of them.

---

## Quick reference — who imports what

| File | Imports from `hospital.js` |
|---|---|
| `App.jsx` | all six action/state functions |
| `Dashboard.jsx` | `queueTickets` |
| `Patients.jsx` | `WARDS`, `getPatientAt`, `linearSearch` |
| `Appointments.jsx` | `DOCTORS`, `REASONS`, `SEVERITY_LABEL`, `queueTickets` |
| `Lab.jsx` | **nothing** — it has its own array |

| File | Imports from React |
|---|---|
| `main.jsx` | `createRoot` only |
| `App.jsx` | `useState`, `useEffect`, `useCallback` |
| `Patients.jsx` | `useState`, `useMemo` |
| `Appointments.jsx` | `useState` |
| `Lab.jsx` | `useState` |

---

## Three sentences to keep in your pocket

1. **"`hospital.js` is the data structures; the pages are just a window onto them."**
2. **"There is one state object in `App.jsx`, and every screen reads it."**
3. **"Reading a known slot is O(1); changing the shape of the array is O(n), and the app
   counts the moves so you can see it."**

---

## Individual Q&A — short answers

| Question | Answer |
|---|---|
| Where is the array? | `patients[]` in `hospital.js`; also `queue.items[]`, `beds[][]`, `rooms[]` |
| Why is there no database? | The assignment is the data structure, not persistence. State is in memory by design. |
| What happens on refresh? | The app reseeds. Deliberate: a stale saved state is a worse demo failure. |
| Which file has the most logic? | `hospital.js`. |
| Which file has the most code? | `Lab.jsx`, but it is repetitive UI; the logic there is five small functions. |
| Can this run without React? | `hospital.js` can — it has no imports. That is why the layers are split. |
| What is `setState` doing? | Replacing the state object, which makes React re-render everything that reads it. |
| Is `splice` the delete? | Yes. `splice(i, 1)` removes one item at `i` and closes the gap, moving everything after it. |
