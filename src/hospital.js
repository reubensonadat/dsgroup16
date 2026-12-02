/* ============================================================
   hospital.js — the whole hospital, expressed as arrays.

   This file is pure JavaScript. No React, no DOM, no imports.
   Everything here is a plain array operation so it can be read,
   explained and tested on its own during the presentation.

   The four arrays:
     1. patients[]        record storage        access O(1), scan O(n)
     2. queue.items[]     circular appointment line
     3. beds[row][col]    2D ward grid          access O(1)
     4. rooms[]           consultation rooms
   ============================================================ */

export const QUEUE_CAPACITY = 12;
export const BEDS_PER_WARD = 6;
export const START_REG_NO = 1001;
export const MAX_LOG = 30;

export const WARDS = [
  { row: 0, name: 'Ward A', label: 'Emergency & Acute', prefix: 'A' },
  { row: 1, name: 'Ward B', label: 'Maternity & Child', prefix: 'B' },
  { row: 2, name: 'Ward C', label: 'General Medicine', prefix: 'C' },
  { row: 3, name: 'Ward D', label: 'Surgical & Recovery', prefix: 'D' },
];

export const DOCTORS = [
  { name: 'Dr. Asante', specialty: 'Emergency & Internal Medicine', room: 'Room 101' },
  { name: 'Dr. Boateng', specialty: 'Maternity & Paediatrics', room: 'Room 102' },
  { name: 'Dr. Larbi', specialty: 'General Practice', room: 'Room 103' },
];

export const REASONS = [
  { label: 'Chest pain / shortness of breath', severity: 1 },
  { label: 'Severe injury / heavy bleeding', severity: 1 },
  { label: 'High fever / suspected malaria', severity: 2 },
  { label: 'Antenatal / paediatric fever', severity: 2 },
  { label: 'Persistent stomach pain', severity: 2 },
  { label: 'General check-up / cold & flu', severity: 3 },
  { label: 'Prescription refill', severity: 3 },
];

export const SEVERITY_LABEL = { 1: 'Emergency', 2: 'Urgent', 3: 'Normal' };

const FIRST = ['Kwame', 'Ama', 'Kofi', 'Akosua', 'Yaw', 'Efua', 'Abena', 'Kojo', 'Adjoa', 'Esi',
  'Nana', 'Afua', 'Fiifi', 'Mabel', 'Kwesi', 'Naa', 'Paa', 'Linda', 'Selina', 'Yaa',
  'Emmanuel', 'Grace', 'Daniel', 'Akua', 'Isaac', 'Mercy', 'Samuel', 'Abigail', 'Felix', 'Joyce'];
const LAST = ['Mensah', 'Owusu', 'Tetteh', 'Frimpong', 'Addo', 'Nyarko', 'Agyei', 'Kyei', 'Asare', 'Badu',
  'Quartey', 'Bediako', 'Danquah', 'Appiah', 'Boateng', 'Antwi', 'Darko', 'Ofori', 'Amponsah', 'Sarpong'];
const DIAGNOSES = ['Malaria', 'Typhoid', 'Hypertension', 'Anaemia', 'Diabetes', 'Cholera',
  'Ulcer', 'Pneumonia', 'Appendicitis', 'Arthritis', 'Cold and Flu', 'Sprain'];
const PREFIXES = ['024', '054', '055', '059', '020', '050', '027', '026'];

/* ---------- tiny helpers ---------- */

function seededInt(seed, mod) {
  const x = Math.sin(seed * 9301 + 49297) * 233280;
  return Math.floor((x - Math.floor(x)) * mod);
}

export function clock() {
  return new Date().toLocaleTimeString('en-GB', {
    hour: '2-digit', minute: '2-digit', second: '2-digit',
  });
}

let eventSeq = 0;
function event(tag, title, detail, cost) {
  eventSeq += 1;
  return { id: `${Date.now()}-${eventSeq}`, tag, title, detail, cost, time: clock() };
}

/* ============================================================
   1. PATIENTS — a contiguous array of records
   ============================================================ */

function seedPatients() {
  const list = [];
  for (let i = 0; i < 24; i++) {
    list.push({
      regNo: START_REG_NO + i,
      name: `${FIRST[i % FIRST.length]} ${LAST[(i * 7) % LAST.length]}`,
      age: 18 + seededInt(i * 3 + 1, 62),
      gender: i % 2 === 0 ? 'Male' : 'Female',
      phone: PREFIXES[i % PREFIXES.length] + String(1000000 + ((i * 38197 + 41209) % 8999999)),
      ward: WARDS[i % WARDS.length].name,
      diagnosis: DIAGNOSES[(i * 5) % DIAGNOSES.length],
      doctor: DOCTORS[i % DOCTORS.length].name,
      status: i % 5 === 0 ? 'Admitted' : 'Outpatient',
    });
  }
  return list;
}

/** O(1) — jump straight to a slot. */
export function getPatientAt(patients, index) {
  if (index < 0 || index >= patients.length) return null;
  return patients[index];
}

/** O(1) — append to the end of the array. */
export function addPatient(patients, data, nextRegNo) {
  const patient = {
    regNo: nextRegNo,
    name: data.name.trim(),
    age: Number(data.age) || 0,
    gender: data.gender,
    phone: (data.phone || '').trim(),
    ward: data.ward,
    diagnosis: data.diagnosis.trim() || 'General consultation',
    doctor: DOCTORS[patients.length % DOCTORS.length].name,
    status: 'Outpatient',
  };
  const next = patients.concat([patient]);
  return { patients: next, patient, index: next.length - 1 };
}

/** O(n) — everything to the right of the gap shifts one slot left. */
export function archivePatient(patients, index) {
  if (index < 0 || index >= patients.length) return { patients, removed: null, shifted: 0 };
  const next = patients.slice();
  const [removed] = next.splice(index, 1);
  return { patients: next, removed, shifted: patients.length - index - 1 };
}

/** O(n) — examine every slot until the list ends. */
export function linearSearch(patients, query) {
  const q = query.trim().toLowerCase();
  const indices = [];
  let comparisons = 0;
  if (!q) return { indices, comparisons, scanned: 0 };
  for (let i = 0; i < patients.length; i++) {
    comparisons += 1;
    const p = patients[i];
    if (
      String(p.regNo).includes(q) ||
      p.name.toLowerCase().includes(q) ||
      p.diagnosis.toLowerCase().includes(q) ||
      p.ward.toLowerCase().includes(q)
    ) indices.push(i);
  }
  return { indices, comparisons, scanned: patients.length };
}

/* ============================================================
   2. QUEUE — a circular array for the appointment line
   ============================================================ */

export function createQueue(capacity = QUEUE_CAPACITY) {
  return { items: new Array(capacity).fill(null), front: 0, rear: 0, count: 0, capacity };
}

/** Read the ring in logical order without changing it. */
export function queueTickets(queue) {
  const out = [];
  for (let i = 0; i < queue.count; i++) {
    out.push(queue.items[(queue.front + i) % queue.capacity]);
  }
  return out;
}

/**
 * O(1) — write at rear, then wrap with %.
 * The slice() is an immutability copy for React; the queue holds a fixed
 * 12 slots, so that copy is constant work too.
 */
export function enqueue(queue, ticket) {
  if (queue.count >= queue.capacity) return { queue, ok: false, reason: 'Queue full' };
  const items = queue.items.slice();
  items[queue.rear] = ticket;
  return {
    queue: { ...queue, items, rear: (queue.rear + 1) % queue.capacity, count: queue.count + 1 },
    ok: true,
  };
}

/** O(1) — read at front, then wrap with %. */
export function dequeue(queue) {
  if (queue.count === 0) return { queue, ticket: null };
  const items = queue.items.slice();
  const ticket = items[queue.front];
  items[queue.front] = null;
  return {
    queue: { ...queue, items, front: (queue.front + 1) % queue.capacity, count: queue.count - 1 },
    ticket,
  };
}

/**
 * O(n) — emergency jump. Rebuilds the ring in priority order, so every
 * ticket behind the insertion point is shifted one slot. This is the
 * deliberate exception to the queue's O(1) rule, and we show its cost.
 */
export function insertBySeverity(queue, ticket) {
  const ordered = queueTickets(queue);
  let at = ordered.findIndex((t) => t.severity > ticket.severity);
  if (at === -1) at = ordered.length;
  const merged = [...ordered.slice(0, at), ticket, ...ordered.slice(at)];
  if (merged.length > queue.capacity) return { queue, ok: false, at, shifted: 0 };

  const items = new Array(queue.capacity).fill(null);
  for (let i = 0; i < merged.length; i++) {
    items[(queue.front + i) % queue.capacity] = merged[i];
  }
  return {
    queue: {
      ...queue,
      items,
      rear: (queue.front + merged.length) % queue.capacity,
      count: merged.length,
    },
    ok: true,
    at,
    shifted: ordered.length - at,
  };
}

/* ============================================================
   3. BEDS — a 2D array: beds[wardRow][bedColumn]
   ============================================================ */

export function createBeds() {
  return WARDS.map((w) =>
    Array.from({ length: BEDS_PER_WARD }, (_, c) => ({
      code: `${w.prefix}${c + 1}`,
      wardRow: w.row,
      col: c,
      wardName: w.name,
      regNo: null,
      patientName: null,
      severity: null,
      recovery: 0,
    })),
  );
}

/** O(R × C) — scan the grid row by row for the first empty bed. */
export function findFreeBed(beds) {
  for (let r = 0; r < beds.length; r++) {
    for (let c = 0; c < beds[r].length; c++) {
      if (beds[r][c].regNo === null) return { row: r, col: c };
    }
  }
  return null;
}

/**
 * The cell write beds[row][col] is O(1). Rebuilding the grid so React sees a
 * new reference costs O(R x C) = 24 cells, which is why the log calls the scan
 * O(R x C) and the write O(1).
 */
export function occupyBed(beds, row, col, patient, severity) {
  return beds.map((cells, r) =>
    cells.map((bed, c) =>
      r === row && c === col
        ? {
            ...bed,
            regNo: patient.regNo,
            patientName: patient.name,
            severity,
            recovery: 0,
          }
        : bed,
    ),
  );
}

/* ============================================================
   4. ROOMS — an array of consultation rooms
   ============================================================ */

export function createRooms() {
  return DOCTORS.map((d, idx) => ({
    idx,
    room: d.room,
    doctorName: d.name,
    specialty: d.specialty,
    status: 'IDLE',
    ticket: null,
    progress: 0,
  }));
}

/* ============================================================
   INITIAL STATE
   ============================================================ */

export function createInitialState() {
  const patients = seedPatients();
  let beds = createBeds();
  let ticketNo = 1041;
  const ticket = (p, reason, severity, doctorIdx, bookedAt) => ({
    ticket: `APT-${ticketNo++}`,
    patientRegNo: p.regNo,
    patientName: p.name,
    patientPhone: p.phone,
    reason,
    severity,
    doctorIdx,
    bookedAt,
  });

  let queue = createQueue();
  const queueSeeds = [
    { i: 3, reason: 2, doctor: 2, at: '07:52:10' },
    { i: 6, reason: 4, doctor: 0, at: '07:55:44' },
    { i: 8, reason: 6, doctor: 1, at: '07:58:02' },
    { i: 10, reason: 3, doctor: 1, at: '08:01:37' },
    { i: 13, reason: 5, doctor: 2, at: '08:04:19' },
    { i: 16, reason: 1, doctor: 0, at: '08:06:51' },
    { i: 19, reason: 6, doctor: 2, at: '08:09:08' },
    { i: 22, reason: 2, doctor: 0, at: '08:11:30' },
  ];
  for (const s of queueSeeds) {
    const p = patients[s.i];
    const reason = REASONS[s.reason];
    queue = enqueue(queue, ticket(p, reason.label, reason.severity, s.doctor, s.at)).queue;
  }

  const rooms = createRooms();
  const roomSeeds = [
    { room: 0, i: 4, reason: 0, progress: 68, ticket: 'APT-1031' },
    { room: 2, i: 12, reason: 3, progress: 41, ticket: 'APT-1033' },
  ];
  for (const s of roomSeeds) {
    const p = patients[s.i];
    rooms[s.room] = {
      ...rooms[s.room],
      status: 'IN_SESSION',
      progress: s.progress,
      ticket: {
        ticket: s.ticket,
        patientRegNo: p.regNo,
        patientName: p.name,
        patientPhone: p.phone,
        reason: REASONS[s.reason].label,
        severity: REASONS[s.reason].severity,
        doctorIdx: s.room,
        bookedAt: '07:40:00',
      },
    };
  }

  const bedSeeds = [
    [0, 0, 0, 1], [0, 1, 9, 1],
    [1, 0, 14, 2], [1, 2, 20, 2],
    [2, 0, 5, 1], [3, 1, 17, 2],
  ];
  for (const [row, col, patientIndex, severity] of bedSeeds) {
    const p = patients[patientIndex];
    beds = occupyBed(beds, row, col, p, severity);
  }

  const log = [
    event('SYSTEM', 'Array engine online', 'Loaded patients[24], queue.items[12], beds[4][6] and rooms[3].', 'O(1) ready'),
    event('TRIAGE', 'Overnight queue carried over', '8 tickets restored into the circular array at front=0, rear=8.', 'O(n) reload'),
    event('ADMIT', 'Beds allocated', '6 patients placed into beds[row][col] by direct 2D index write.', 'O(1) write'),
  ];

  return {
    patients,
    queue,
    rooms,
    beds,
    served: [],
    log,
    nextTicket: ticketNo,
    nextRegNo: START_REG_NO + patients.length,
    cycle: 0,
  };
}

/* ============================================================
   AUTOPILOT — one tick of hospital life
   ============================================================ */

export function runCycle(state) {
  const events = [];
  const patients = state.patients;
  const rooms = state.rooms.map((r) => ({ ...r }));
  let beds = state.beds.map((row) => row.map((b) => ({ ...b })));
  let queue = state.queue;
  const served = [...state.served];

  // 1. advance every consultation
  for (const room of rooms) {
    if (room.status !== 'IN_SESSION' || !room.ticket) continue;
    room.progress = Math.min(100, room.progress + 34);
    if (room.progress < 100) continue;

    const done = room.ticket;
    served.unshift({ ...done, finishedAt: clock() });
    events.push(
      event('DISCHARGE', `Consultation finished · ${done.ticket}`,
        `${done.patientName} seen by ${room.doctorName}. ${room.room} reset to idle.`, 'O(1)'),
    );

    // emergency cases are auto-admitted, straight into a free cell
    if (done.severity === 1) {
      const free = findFreeBed(beds);
      const patient = patients.find((p) => p.regNo === done.patientRegNo);
      if (free && patient) {
        beds = occupyBed(beds, free.row, free.col, patient, done.severity);
        events.push(
          event('ADMIT', `Auto-admitted to bed ${beds[free.row][free.col].code}`,
            `${patient.name} written to beds[${free.row}][${free.col}] in ${WARDS[free.row].name}.`, 'O(R×C)'),
        );
      }
    }

    room.status = 'IDLE';
    room.ticket = null;
    room.progress = 0;
  }

  // 2. seat the next patient from the front of the ring
  for (const room of rooms) {
    if (room.status !== 'IDLE' || queue.count === 0) continue;
    const res = dequeue(queue);
    queue = res.queue;
    room.status = 'IN_SESSION';
    room.ticket = res.ticket;
    room.progress = 12;
    events.push(
      event('CALL', `Called ${res.ticket.ticket} → ${room.room}`,
        `${res.ticket.patientName} dequeued from the front of the ring in O(1).`, 'O(1) dequeue'),
    );
  }

  // 3. beds recover, then free themselves
  let discharged = 0;
  for (let r = 0; r < beds.length; r++) {
    for (let c = 0; c < beds[r].length; c++) {
      const bed = beds[r][c];
      if (bed.regNo === null) continue;
      bed.recovery += 1;
      if (bed.recovery >= 5 && discharged < 1) {
        discharged += 1;
        events.push(
          event('DISCHARGE', `Bed ${bed.code} cleared`,
            `${bed.patientName} recovered. Cell beds[${r}][${c}] set back to null.`, 'O(1) write'),
        );
        beds[r][c] = { ...bed, regNo: null, patientName: null, severity: null, recovery: 0 };
      }
    }
  }

  return {
    ...state,
    queue,
    rooms,
    beds,
    served: served.slice(0, 40),
    log: [...events.reverse(), ...state.log].slice(0, MAX_LOG),
    cycle: state.cycle + 1,
  };
}

/* ============================================================
   MANUAL ACTIONS
   ============================================================ */

export function bookAppointment(state, { patientRegNo, reasonLabel, severity, doctorIdx, priority }) {
  const patient = state.patients.find((p) => p.regNo === patientRegNo);
  if (!patient) return { state, ok: false, message: 'Patient not found' };

  const ticket = {
    ticket: `APT-${state.nextTicket}`,
    patientRegNo: patient.regNo,
    patientName: patient.name,
    patientPhone: patient.phone,
    reason: reasonLabel,
    severity,
    doctorIdx,
    bookedAt: clock(),
  };

  const result = priority
    ? insertBySeverity(state.queue, ticket)
    : enqueue(state.queue, ticket);

  if (!result.ok) return { state, ok: false, message: 'The queue is full' };

  const entry = priority
    ? event('TRIAGE', `Priority insert · ${ticket.ticket}`,
        `${SEVERITY_LABEL[severity]} case placed at position ${result.at + 1}; ${result.shifted} ticket(s) shifted.`, `O(n) · ${result.shifted} shift`)
    : event('BOOK', `Booked ${ticket.ticket}`,
        `${patient.name} appended at rear = ${state.queue.rear}, wrapped with %.`, 'O(1) enqueue');

  return {
    state: {
      ...state,
      queue: result.queue,
      nextTicket: state.nextTicket + 1,
      log: [entry, ...state.log].slice(0, MAX_LOG),
    },
    ok: true,
    ticket,
    message: priority
      ? result.shifted > 0
        ? `${ticket.ticket} placed at position ${result.at + 1} — ${result.shifted} ticket(s) shifted`
        : `${ticket.ticket} is the lowest triage level — nothing shifted`
      : `${ticket.ticket} added to the rear of the queue`,
  };
}

export function callNextPatient(state) {
  if (state.queue.count === 0) return { state, ok: false, message: 'Nobody is waiting' };
  const idle = state.rooms.findIndex((r) => r.status === 'IDLE');
  if (idle === -1) return { state, ok: false, message: 'All three rooms are busy' };

  const res = dequeue(state.queue);
  const rooms = state.rooms.map((r) => ({ ...r }));
  rooms[idle] = { ...rooms[idle], status: 'IN_SESSION', ticket: res.ticket, progress: 12 };
  const entry = event('CALL', `Called ${res.ticket.ticket} → ${rooms[idle].room}`,
    `${res.ticket.patientName} read from queue.items[front] and sent to ${rooms[idle].doctorName}.`, 'O(1) dequeue');

  return {
    state: { ...state, queue: res.queue, rooms, log: [entry, ...state.log].slice(0, MAX_LOG) },
    ok: true,
    message: `${res.ticket.ticket} called to ${rooms[idle].room}`,
  };
}
