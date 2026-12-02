"""Builds PRESENTATION_SCRIPT.docx — run-of-show, opening script and speaker cues."""

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

TEAL = RGBColor(0x0F, 0x76, 0x6E)
DARK = RGBColor(0x11, 0x18, 0x27)
GREY = RGBColor(0x6B, 0x72, 0x80)
AMBER = RGBColor(0xB4, 0x53, 0x09)

doc = Document()

# ---------- page setup ----------
sec = doc.sections[0]
sec.top_margin = Cm(2.0)
sec.bottom_margin = Cm(2.0)
sec.left_margin = Cm(2.2)
sec.right_margin = Cm(2.2)

# ---------- base styles ----------
normal = doc.styles["Normal"]
normal.font.name = "Calibri"
normal.font.size = Pt(10.5)
normal.font.color.rgb = DARK
normal.paragraph_format.space_after = Pt(4)
normal.paragraph_format.line_spacing = 1.12

for name, size, color, before, after in [
    ("Heading 1", 16, TEAL, 16, 6),
    ("Heading 2", 12.5, DARK, 12, 3),
    ("Heading 3", 11, TEAL, 8, 2),
]:
    st = doc.styles[name]
    st.font.name = "Calibri"
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.color.rgb = color
    st.paragraph_format.space_before = Pt(before)
    st.paragraph_format.space_after = Pt(after)
    st.paragraph_format.keep_with_next = True

doc.core_properties.title = "MediTrack — Presentation Script and Speaker Cues"
doc.core_properties.author = "Group 16"


# ---------- helpers ----------
def shade(cell, color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), color)
    tcPr.append(shd)


def para(text="", size=10.5, bold=False, italic=False, color=None, space_after=4, align=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    if align is not None:
        p.alignment = align
    r = p.add_run(text)
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    if color:
        r.font.color.rgb = color
    return p


def rich(parts, space_after=4):
    """parts: list of (text, bold, italic, color)"""
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    for text, bold, italic, color in parts:
        r = p.add_run(text)
        r.bold = bold
        r.italic = italic
        if color:
            r.font.color.rgb = color
    return p


def bullet(text, bold_lead=None):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(2)
    if bold_lead:
        r = p.add_run(bold_lead)
        r.bold = True
        p.add_run(text)
    else:
        p.add_run(text)
    return p


def label_line(label, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(label + "  ")
    r.bold = True
    r.font.size = Pt(9)
    r.font.color.rgb = TEAL
    r2 = p.add_run(text)
    r2.font.size = Pt(10)
    return p


def callout(text, fill="F0FDFA"):
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = t.rows[0].cells[0]
    shade(cell, fill)
    cell.paragraphs[0].text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(text)
    r.font.size = Pt(10)
    r.italic = True
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def footer_page_numbers():
    footer = sec.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("MediTrack · Group 16 · page ")
    run.font.size = Pt(8)
    run.font.color.rgb = GREY
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    r = OxmlElement("w:r")
    t = OxmlElement("w:t")
    t.text = "1"
    r.append(t)
    fld.append(r)
    p._p.append(fld)


footer_page_numbers()

# ============================================================
# COVER BLOCK
# ============================================================
p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(0)
r = p.add_run("MediTrack")
r.bold = True
r.font.size = Pt(30)
r.font.color.rgb = TEAL

p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(2)
r = p.add_run("Presentation Script & Speaker Cues")
r.font.size = Pt(15)
r.font.color.rgb = GREY

para(
    "Data Structures · Group 16 · Array (groups 13–18)",
    size=10, color=GREY, space_after=2,
)
para("Hospital Management System built on arrays", size=10, color=GREY, space_after=14)

callout(
    "How to use this sheet: each speaker reads only their own block. The bullets are cues, "
    "not lines to memorise — say them in your own words. Every block ends with a landing "
    "line and a handover. Total run time is about 12 minutes plus questions."
)

# ============================================================
# RUN OF SHOW
# ============================================================
doc.add_heading("Run of show", level=1)

rows = [
    ("1", "Opening", "What the app is, and the road map", "90 s", "Title slide"),
    ("2", "The array", "Why an array, and its three costs", "75 s", "Theory slide"),
    ("3", "Architecture", "Files, layers, how to run it", "70 s", "Terminal / code"),
    ("4", "Dashboard", "Four arrays on one screen", "60 s", "Dashboard"),
    ("5", "Patients — read", "O(1) versus O(n), side by side", "80 s", "Patients"),
    ("6", "Patients — change", "Append O(1) versus archive O(n)", "70 s", "Patients"),
    ("7", "The ring", "Circular queue, front/rear, wrap", "75 s", "Appointments"),
    ("8", "The exception", "Priority insert, the one O(n)", "70 s", "Appointments"),
    ("9", "Array Lab", "Break the array, watch the cost", "70 s", "Array Lab"),
    ("10", "Autopilot & close", "It runs itself, then the summary", "90 s", "Dashboard"),
]

table = doc.add_table(rows=1, cols=5)
table.style = "Table Grid"
table.alignment = WD_TABLE_ALIGNMENT.CENTER
hdr = table.rows[0].cells
for i, h in enumerate(["#", "Speaker", "Covers", "Time", "On screen"]):
    hdr[i].text = ""
    r = hdr[i].paragraphs[0].add_run(h)
    r.bold = True
    r.font.size = Pt(9)
    shade(hdr[i], "CCFBF1")

for row in rows:
    cells = table.add_row().cells
    for i, val in enumerate(row):
        cells[i].text = ""
        r = cells[i].paragraphs[0].add_run(val)
        r.font.size = Pt(9)
        if i == 0:
            r.bold = True

widths = [Cm(1.0), Cm(3.4), Cm(7.2), Cm(1.6), Cm(3.2)]
for r in table.rows:
    for i, w in enumerate(widths):
        r.cells[i].width = w

para(
    "Total ≈ 12 minutes. Write each speaker's name in the second column before you print. "
    "If you must cut, drop block 4 or 9 — never block 5, 7 or 10.",
    size=9, italic=True, color=GREY, space_after=10,
)

# ============================================================
# OPENING SCRIPT
# ============================================================
doc.add_heading("The opening, word for word", level=1)
para(
    "Person 1 reads this. It is 45 seconds; leave a beat after each full stop.",
    size=9, italic=True, color=GREY,
)

script = [
    "Good morning everyone. We are Group 16, and our assigned data structure is the array.",
    "We built MediTrack — a hospital management system that runs entirely on arrays: the "
    "patient records, the appointment line, the ward beds and the consultation rooms.",
    "Over the next twelve minutes, each member will show one small part of it.",
    "I will set up the problem. Then we explain why an array, and what it costs. We show how "
    "the code is organised, then walk through the four screens — records, appointments, and a "
    "sandbox where you can watch the array break.",
    "We finish by letting the hospital run itself, and by being honest about what arrays are "
    "bad at.",
    "One promise before we start: every number you see comes from an array, and every "
    "operation on screen reports its own cost. Person 2 will explain what that means.",
]

for line in script:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.6)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(line)
    r.font.size = Pt(11)

# ============================================================
# APP STRUCTURE
# ============================================================
doc.add_heading("The structure of the application", level=1)
para(
    "This is the one diagram to draw on the board, or to point at on the architecture slide.",
    size=9, italic=True, color=GREY,
)

diagram = [
    ("index.html", "the single page the browser loads — one empty <div id=\"root\">"),
    ("src/main.jsx", "starts React and wraps the app in the router"),
    ("src/App.jsx", "holds ALL the state, defines the six actions, runs the autopilot timer"),
    ("src/pages/", "four screens that only display state and call actions"),
    ("src/hospital.js", "the data structures — four arrays, no React, no imports"),
]

t = doc.add_table(rows=0, cols=2)
t.style = "Table Grid"
for name, desc in diagram:
    cells = t.add_row().cells
    cells[0].text = ""
    r = cells[0].paragraphs[0].add_run(name)
    r.bold = True
    r.font.size = Pt(9.5)
    r.font.color.rgb = TEAL
    cells[1].text = ""
    r = cells[1].paragraphs[0].add_run(desc)
    r.font.size = Pt(9.5)
    cells[0].width = Cm(3.8)
    cells[1].width = Cm(12.4)

para("", space_after=2)
rich(
    [
        ("The rule: ", True, False, TEAL),
        ("pages display, App.jsx decides, hospital.js calculates.", False, False, None),
    ]
)
para(
    "That separation is the reason hospital.js contains no React — it could run in a terminal "
    "on its own. If you are asked one architecture question, that is the answer.",
    size=10,
)

doc.add_page_break()

# ============================================================
# SPEAKER BLOCKS
# ============================================================
doc.add_heading("Speaker cues", level=1)
para(
    "Each block: what you cover, what to click, what to say, the line to land, and who follows.",
    size=9, italic=True, color=GREY, space_after=8,
)

speakers = [
    {
        "n": "1",
        "title": "Opening — what this is",
        "time": "90 seconds",
        "screen": "Title slide, then the app on the Dashboard",
        "covers": "The greeting, the assignment, the one-sentence pitch, and the road map.",
        "cues": [
            ("Group and assignment: ", "“Group 16, and our data structure is the array.”"),
            ("The system: ", "“MediTrack — a hospital management system.”"),
            ("The four arrays: ", "patients, the appointment queue, the ward beds, the rooms."),
            ("The road map: ", "why an array → the code → the four screens → live automation."),
            ("Set the promise: ", "“Every number on screen comes from an array.”"),
        ],
        "landing": "Everything you are about to see is an array.",
        "handover": "“Person 2 will explain why an array, and what it costs.”",
        "asked": "“Is this a real hospital system?” — “It is a working model of one: the same records, queue and bed allocation, scaled to a demo.”",
    },
    {
        "n": "2",
        "title": "The array — why, and what it costs",
        "time": "75 seconds",
        "screen": "Theory slide (three lines and one diagram)",
        "covers": "The definition, the three costs, and the four arrays that make up the app.",
        "cues": [
            ("Definition: ", "consecutive slots in memory, numbered from 0."),
            ("Why reading is instant: ", "the address is start + i × size — one calculation, no loop."),
            ("Why insert and delete are slow: ", "the slots are adjacent, so opening or closing a gap moves everything after it."),
            ("Why search is slow: ", "there is no order by value, so it checks slot 0, then 1, then 2…"),
            ("Name the four arrays: ", "patients[], queue.items[], beds[row][col], rooms[]."),
        ],
        "landing": "One structure, three costs: O(1) to read, O(n) to reshape, O(n) to search.",
        "handover": "“Person 3 will show how those arrays are organised in the code.”",
        "asked": "“Why not a linked list?” — “Insertion would be cheaper, but jumping to slot i would become a walk. A hospital list is read far more often than it is reshaped.”",
    },
    {
        "n": "3",
        "title": "Architecture — where everything lives",
        "time": "70 seconds",
        "screen": "Editor open on the file tree, then hospital.js",
        "covers": "The five layers and the one rule that connects them.",
        "cues": [
            ("index.html: ", "one page, one empty div — this is a single-page application."),
            ("main.jsx: ", "mounts React and adds the router; the URL changes with a #."),
            ("App.jsx: ", "one state object and six actions — the only place state changes."),
            ("hospital.js: ", "the four arrays and their functions; point at the top of the file."),
            ("pages/: ", "four screens that only read state and call actions."),
        ],
        "landing": "The data structures are separate from the interface — that is why hospital.js has no React in it.",
        "handover": "“Person 4 will start with the screen that shows all four arrays at once.”",
        "asked": "“Why is there no database?” — “The assignment is the data structure. State lives in memory; a refresh reseeds it deliberately, so a demo can never start from a broken saved state.”",
    },
    {
        "n": "4",
        "title": "Dashboard — four arrays on one screen",
        "time": "60 seconds",
        "screen": "Dashboard",
        "covers": "The stats, the array strip, the rooms and the bed grid.",
        "cues": [
            ("The strip is the array: ", "each cell prints its own index, [0], [1], [2]…"),
            ("Colour has meaning: ", "green = waiting in the queue, amber = in a consultation."),
            ("Stats are counts: ", "waiting = queue.count; beds used = a filter over the 2D grid."),
            ("Beds are a 2D array: ", "four wards, six beds each — beds[row][col]."),
            ("The log prints cost: ", "every automated action carries O(1) or O(n)."),
        ],
        "landing": "This whole screen is four arrays, drawn sideways.",
        "handover": "“Person 5 will show why reading one slot is instant — and why finding one is not.”",
        "asked": "“Is the strip a table?” — “No. It is the array rendered in slot order; the number in the corner is the index, not a row number.”",
    },
    {
        "n": "5",
        "title": "Patients — the O(1) versus O(n) moment",
        "time": "80 seconds",
        "screen": "Patients",
        "covers": "Search first, then direct access. This is the most important block — do not rush it.",
        "cues": [
            ("Type “ama” slowly: ", "point at the badge — 24 comparisons over 24 slots."),
            ("Say why: ", "it does not know where the record is, so it walks from slot 0."),
            ("Clear the search, then click any row: ", "the panel shows const p = patients[7];"),
            ("Read both numbers out loud: ", "24 comparisons to find a name, 0 to read slot 7."),
            ("Explain the jump: ", "the computer calculates the address; nothing is compared."),
        ],
        "landing": "Same record — the difference is whether you know the slot.",
        "handover": "“Person 6 will show what happens when the array has to change shape.”",
        "asked": "“Why not binary search?” — “It needs sorted data. Sorting costs O(n log n), and every append would break the order — we would lose the O(1) append we just showed.”",
    },
    {
        "n": "6",
        "title": "Patients — append versus archive",
        "time": "70 seconds",
        "screen": "Patients",
        "covers": "The cheap change and the expensive change, on the same screen.",
        "cues": [
            ("Register a patient: ", "the toast says pushed at patients[24] — O(1)."),
            ("Say why: ", "the new record goes past the last used slot; nothing moves."),
            ("Now archive a row near the top: ", "the toast reports how many records shifted left."),
            ("Say the number: ", "for example, 22 records moved one slot — that is the O(n)."),
            ("Distinguish the two numbers: ", "regNo 1001… is permanent; the index is a live position."),
        ],
        "landing": "Growing at the end is free. Cutting in the middle is not.",
        "handover": "“Person 7 will show a queue that avoids that shifting completely.”",
        "asked": "“Why not just leave a hole?” — “Holes waste slots and break the index-to-record mapping. Real systems archive the record and keep the array dense.”",
    },
    {
        "n": "7",
        "title": "Appointments — the circular array",
        "time": "75 seconds",
        "screen": "Appointments",
        "covers": "Front, rear, wrapping, and why nothing shifts.",
        "cues": [
            ("Point at the markers: ", "front and rear are two integers, not two lists."),
            ("Book one ticket: ", "rear moves one slot right; no other slot changes."),
            ("Book until the ring fills: ", "rear wraps from slot 11 to slot 0 — that is the %."),
            ("Call next: ", "front moves one slot; the queue count drops by one."),
            ("Show the two orders: ", "physical slots above, logical order below."),
        ],
        "landing": "A plain array queue shifts everybody; a ring just moves two numbers.",
        "handover": "“Person 8 will show the one case where we deliberately give that up.”",
        "asked": "“Why only 12 slots?” — “A fixed capacity means bounded memory and constant work. When it is full, the app refuses the booking instead of writing past the array.”",
    },
    {
        "n": "8",
        "title": "The exception — priority insert",
        "time": "70 seconds",
        "screen": "Appointments",
        "covers": "Severity, the O(n) insert, and why it is worth paying.",
        "cues": [
            ("The reason field sets triage: ", "chest pain is Emergency, check-up is Normal."),
            ("Press Insert by severity: ", "the toast reports how many tickets were displaced."),
            ("Say the cost: ", "the ring is rebuilt, so this is the one O(n) in the queue."),
            ("Justify it: ", "a FIFO line could put an emergency behind eleven normal cases."),
            ("Mention the upgrade: ", "a priority heap would make this O(log n) — future work."),
        ],
        "landing": "We pay O(n) only when the line has to be reordered for a critical case.",
        "handover": "“Person 9 will let you break the array yourself and watch the cost.”",
        "asked": "“So your queue is not really O(1)?” — “Enqueue and dequeue are O(1). The priority insert is the deliberate exception, and we show its exact cost every time.”",
    },
    {
        "n": "9",
        "title": "Array Lab — watch the cost",
        "time": "70 seconds",
        "screen": "Array Lab",
        "covers": "A separate array where every operation reports its own cost.",
        "cues": [
            ("Say what it is: ", "a sandbox — break it and the hospital is unaffected."),
            ("Read index 6: ", "one cell lights up; the log says one jump."),
            ("Delete index 0: ", "the log reports nine elements shifted left."),
            ("Insert at index 1: ", "seven elements shifted right to open the gap."),
            ("Search “Kojo”: ", "seven comparisons — it checked slots 0 to 6."),
        ],
        "landing": "This page does not describe the cost — it charges it.",
        "handover": "“Person 10 will let the whole hospital run itself, and close.”",
        "asked": "“Why a separate array?” — “So an examiner can push any index without damaging the demo, and so the structure is shown with nothing else attached.”",
    },
    {
        "n": "10",
        "title": "Autopilot, summary, close",
        "time": "90 seconds",
        "screen": "Dashboard",
        "covers": "One live tick, the complexity summary, the honest limitations, and the close.",
        "cues": [
            ("Press Autopilot: ", "narrate one tick — a room finishes, the bed frees, the next ticket is called."),
            ("Point at the log: ", "each line carries its own O(1) or O(n)."),
            ("Recap three rows only: ", "read O(1), append O(1), insert/delete O(n), search O(n)."),
            ("Be honest: ", "no edit, no sorting, no database, no undo — undo belongs to the stack group."),
            ("Close: ", "“Arrays are fast to read and expensive to reshape. That trade-off is our project.”"),
        ],
        "landing": "We chose the array because a hospital reads far more than it reshapes.",
        "handover": "“Thank you — we are happy to take questions, and each of us can speak to their part.”",
        "asked": "“What would you add next?” — “A hash index over patients would make search O(1) average, and a priority heap would make triage O(log n).”",
    },
]

def speaker_block(s):
    doc.add_heading(f"Person {s['n']} · {s['title']}", level=2)
    label_line("TIME", s["time"])
    label_line("SCREEN", s["screen"])
    label_line("COVERS", s["covers"])

    para("Cues", size=9, bold=True, color=TEAL, space_after=2)
    for lead, text in s["cues"]:
        bullet(text, bold_lead=lead)

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run("Landing line:  ")
    r.bold = True
    r.font.size = Pt(9)
    r.font.color.rgb = TEAL
    r2 = p.add_run(f"“{s['landing']}”")
    r2.italic = True
    r2.bold = True
    r2.font.size = Pt(10)

    label_line("HANDOVER", s["handover"])
    label_line("IF ASKED", s["asked"])

    # thin separator
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "4")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "E5E7EB")
    pBdr.append(bottom)
    pPr.append(pBdr)


for s in speakers:
    speaker_block(s)

doc.add_page_break()

# ============================================================
# CONTINGENCY
# ============================================================
doc.add_heading("If something goes wrong", level=1)

doc.add_heading("Someone is absent", level=3)
for text in [
    "Person 2 absent → Person 1 reads the three cost sentences (read O(1) / reshape O(n) / search O(n)) and skips the slide.",
    "Person 4 absent → Person 5 opens with one sentence: “This screen is four arrays drawn sideways,” then searches.",
    "Person 6 absent → Person 5 archives one row after the direct-access moment and says the shift number.",
    "Person 8 absent → Person 7 books an emergency reason and presses Insert by severity, then says “that shift is the O(n) we pay for triage.”",
    "Person 9 absent → skip the Lab. Give the extra 30 seconds to Person 10’s live tick.",
]:
    bullet(text)

doc.add_heading("The demo misbehaves", level=3)
for text in [
    "Refresh or lost state → the app reseeds. Restart from Person 4, not from the top.",
    "Queue full → press the reset arrow on the Dashboard, then continue with Person 7.",
    "Server stopped → run npm run dev again. Never double-click index.html; it will not run.",
    "Fonts look plain → the venue Wi-Fi dropped; the layout is fine, keep going.",
]:
    bullet(text)

doc.add_heading("You are short on time", level=3)
para(
    "Cut block 4 (Dashboard tour) and block 9 (Array Lab). Keep blocks 1, 2, 5, 7 and 10 — that "
    "is the argument: what an array is, O(1) versus O(n), the ring, and the live run.",
    size=10,
)

# ============================================================
# CHECKLIST
# ============================================================
doc.add_heading("Five minutes before you are called", level=1)
for text in [
    "Start the server (npm run dev) while the previous group is still presenting.",
    "Open the browser at the printed address and press the Dashboard reset arrow so everyone starts from the same data.",
    "Full screen, zoom at 100%. Close Slack, WhatsApp and notifications.",
    "Agree who holds the mouse for blocks 4–6 and who holds it for 7–8. Hand it over visibly, not silently.",
    "Every speaker says their landing line. If a block runs long, drop cues — never the landing line.",
]:
    bullet(text)

# ============================================================
# CHEAT SHEET
# ============================================================
doc.add_heading("One-page cheat sheet", level=1)

doc.add_heading("The four lines", level=3)
for code, note in [
    ("return patients[index];", "O(1) — one address calculation"),
    ("patients.concat([patient]);", "O(1) — write past the last slot"),
    ("next.splice(index, 1);", "O(n) — close the gap, everything shifts"),
    ("for (let i = 0; i < n; i++) { … }", "O(n) — walk until found"),
    ("rear = (rear + 1) % 12;", "O(1) — the ring wraps"),
]:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(code)
    r.font.name = "Consolas"
    r.font.size = Pt(9.5)
    r.font.color.rgb = TEAL
    r2 = p.add_run("    " + note)
    r2.font.size = Pt(9)
    r2.font.color.rgb = GREY

doc.add_heading("The three sentences", level=3)
for text in [
    "“hospital.js is the data structures; the pages are just a window onto them.”",
    "“There is one state object in App.jsx, and every screen reads it.”",
    "“Reading a known slot is O(1); reshaping the array is O(n), and the app counts the moves.”",
]:
    bullet(text)

doc.add_heading("Complexity, if someone points at the screen", level=3)
t = doc.add_table(rows=1, cols=3)
t.style = "Table Grid"
h = t.rows[0].cells
for i, v in enumerate(["Operation", "Cost", "One reason"]):
    h[i].text = ""
    r = h[i].paragraphs[0].add_run(v)
    r.bold = True
    r.font.size = Pt(9)
    shade(h[i], "CCFBF1")

for op, cost, why in [
    ("Read arr[i]", "O(1)", "index arithmetic, no loop"),
    ("Append", "O(1)", "write past the last slot"),
    ("Insert / delete at i", "O(n)", "everything after i shifts"),
    ("Search by value", "O(n)", "no order, so it walks"),
    ("Enqueue / dequeue", "O(1)", "one write or read, then %"),
    ("Priority insert", "O(n)", "the ring is rebuilt"),
    ("beds[row][col]", "O(1)", "row × width + column"),
    ("Find a free bed", "O(4×6)", "scan the grid"),
]:
    c = t.add_row().cells
    for i, v in enumerate([op, cost, why]):
        c[i].text = ""
        r = c[i].paragraphs[0].add_run(v)
        r.font.size = Pt(9)
        if i == 1:
            r.bold = True

para(
    "Check one thing: this document says Group 16, taken from the repository name "
    "dsgroup16. If your official group number is different, change it in the title and in "
    "Person 1's opening before you print.",
    size=8.5, italic=True, color=GREY, space_after=0,
)

doc.save("PRESENTATION_SCRIPT.docx")
print("saved PRESENTATION_SCRIPT.docx")
print("Group number used: 16 (from the repository name dsgroup16).")
