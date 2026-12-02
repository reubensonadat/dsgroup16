"""Builds PRESENTATION_SCRIPT.docx — a read-aloud script, one block per speaker."""

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

TEAL = RGBColor(0x0F, 0x76, 0x6E)
DARK = RGBColor(0x11, 0x18, 0x27)
GREY = RGBColor(0x6B, 0x72, 0x80)

doc = Document()

sec = doc.sections[0]
sec.top_margin = Cm(2.0)
sec.bottom_margin = Cm(2.0)
sec.left_margin = Cm(2.4)
sec.right_margin = Cm(2.4)

normal = doc.styles["Normal"]
normal.font.name = "Calibri"
normal.font.size = Pt(11.5)
normal.font.color.rgb = DARK
normal.paragraph_format.space_after = Pt(8)
normal.paragraph_format.line_spacing = 1.3

for name, size, color, before, after in [
    ("Heading 1", 17, TEAL, 18, 8),
    ("Heading 2", 14, DARK, 16, 4),
]:
    st = doc.styles[name]
    st.font.name = "Calibri"
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.color.rgb = color
    st.paragraph_format.space_before = Pt(before)
    st.paragraph_format.space_after = Pt(after)
    st.paragraph_format.keep_with_next = True

doc.core_properties.title = "MediTrack — Presentation Script"
doc.core_properties.author = "Group 16"


def shade(cell, color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), color)
    tcPr.append(shd)


def para(text="", size=None, bold=False, italic=False, color=None,
         space_after=None, before=None, indent=None, align=None, spacing=None):
    p = doc.add_paragraph()
    if space_after is not None:
        p.paragraph_format.space_after = Pt(space_after)
    if before is not None:
        p.paragraph_format.space_before = Pt(before)
    if indent is not None:
        p.paragraph_format.left_indent = Cm(indent)
    if spacing is not None:
        p.paragraph_format.line_spacing = spacing
    if align is not None:
        p.alignment = align
    r = p.add_run(text)
    if size:
        r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    if color:
        r.font.color.rgb = color
    return p


def script(text):
    """A spoken paragraph: indented, comfortable line length, larger type."""
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.5)
    p.paragraph_format.space_after = Pt(9)
    p.paragraph_format.line_spacing = 1.35
    r = p.add_run(text)
    r.font.size = Pt(11.5)
    return p


def rule():
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(10)
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "4")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "E5E7EB")
    pBdr.append(bottom)
    pPr.append(pBdr)


def footer_page_numbers():
    p = sec.footer.paragraphs[0]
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
# COVER
# ============================================================
para("MediTrack", size=30, bold=True, color=TEAL, space_after=2)
para("Presentation Script", size=17, color=GREY, space_after=6)
para("A hospital management system built on arrays", size=11, color=GREY, space_after=2)
para("Group 16 · Data Structures · Array (groups 13–18)", size=10, color=GREY, space_after=14)

t = doc.add_table(rows=1, cols=1)
t.alignment = WD_TABLE_ALIGNMENT.CENTER
cell = t.rows[0].cells[0]
shade(cell, "F0FDFA")
cell.paragraphs[0].text = ""
p = cell.paragraphs[0]
p.paragraph_format.space_before = Pt(6)
p.paragraph_format.space_after = Pt(6)
r = p.add_run(
    "How to use this: the paragraphs in each block are written the way you should say "
    "them. Read yours out loud twice before the day, then on stage speak from the ideas, "
    "not the page. The grey line under each heading tells you what to show. Ten blocks, "
    "about twelve minutes."
)
r.font.size = Pt(10)
r.italic = True

# ============================================================
# RUN OF SHOW
# ============================================================
doc.add_heading("Who speaks, and when", level=1)

rows = [
    ("1", "Opening", "What this is and where we are going", "90 s"),
    ("2", "The array", "What it is and what it costs", "75 s"),
    ("3", "The code", "The five files and the one rule", "70 s"),
    ("4", "Dashboard", "Four arrays on one screen", "60 s"),
    ("5", "Reading a record", "O(1) against O(n)", "80 s"),
    ("6", "Changing a record", "Append against archive", "70 s"),
    ("7", "The queue", "The circular array and the wrap", "75 s"),
    ("8", "Triage", "The one place we pay O(n)", "70 s"),
    ("9", "The Lab", "Break the array and watch", "70 s"),
    ("10", "Autopilot", "It runs itself, then we close", "90 s"),
]

table = doc.add_table(rows=1, cols=4)
table.style = "Table Grid"
hdr = table.rows[0].cells
for i, h in enumerate(["#", "Speaker", "What they cover", "Time"]):
    hdr[i].text = ""
    r = hdr[i].paragraphs[0].add_run(h)
    r.bold = True
    r.font.size = Pt(9.5)
    shade(hdr[i], "CCFBF1")

for row in rows:
    cells = table.add_row().cells
    for i, val in enumerate(row):
        cells[i].text = ""
        r = cells[i].paragraphs[0].add_run(val)
        r.font.size = Pt(9.5)

for r in table.rows:
    r.cells[0].width = Cm(1.0)
    r.cells[1].width = Cm(4.4)
    r.cells[2].width = Cm(9.4)
    r.cells[3].width = Cm(1.8)

para(
    "Write your names in the Speaker column before you print. Total is about twelve minutes; "
    "if you must cut, drop block 4 or 9.",
    size=9.5, italic=True, color=GREY, before=6, space_after=12,
)

# ============================================================
# SPEAKERS
# ============================================================
doc.add_page_break()
doc.add_heading("The script", level=1)
para(
    "One block each. Speak slowly enough that the numbers land — they are the argument.",
    size=10, italic=True, color=GREY, space_after=12,
)

speakers = [
    {
        "n": "1",
        "title": "Opening — what this is",
        "show": "Title slide, then the Dashboard on screen behind you.",
        "lines": [
            "Good morning everyone. We are Group 16, and our assigned data structure is the array.",
            "We built MediTrack, a hospital management system that runs entirely on arrays. The "
            "patient records are an array. The appointment line is an array. The ward beds are a "
            "two-dimensional array, and the consultation rooms are an array too.",
            "Over the next twelve minutes, each member will show one small part of it. I will set "
            "up the problem. Then we explain why an array, and what it costs. We show how the code "
            "is organised, and then walk through the four screens: the dashboard, the patient "
            "records, the appointment queue, and a sandbox where you can watch the array break.",
            "We finish by letting the hospital run itself, and by being honest about what arrays "
            "are bad at.",
            "One promise before we start. Every number you see comes from an array, and every "
            "operation on screen reports its own cost.",
        ],
        "landing": "So — everything you are about to see is an array.",
        "next": "Person 2 will explain what that means, and what it costs.",
    },
    {
        "n": "2",
        "title": "The array — what it is and what it costs",
        "show": "Theory slide: three short lines, or the whiteboard.",
        "lines": [
            "An array is a block of consecutive slots in memory, numbered from zero.",
            "Because the slots are consecutive, the computer can calculate exactly where slot i "
            "begins: the start of the block, plus i times the size of one slot. That is why "
            "reading arr[i] is instant. It is one calculation, not a search.",
            "But the same layout is the weakness. The slots are fixed and adjacent, so if you "
            "insert in the middle, every element after that point has to move one place to the "
            "right. Delete, and they all move left to close the gap. That is the O(n).",
            "And because an array has no order by value, finding a name means checking slot zero, "
            "then one, then two, until you find it. That is also O(n).",
            "So: one structure, three costs. Constant to read, linear to reshape, linear to search.",
            "In our app that means four arrays — the patient records, the queue, the bed grid, and "
            "the rooms.",
        ],
        "landing": "Constant to read, linear to reshape, linear to search. That is the whole trade-off.",
        "next": "Person 3 will show how those arrays are organised in the code.",
    },
    {
        "n": "3",
        "title": "The code — five files and one rule",
        "show": "The file tree in the editor, then hospital.js.",
        "lines": [
            "There are five things worth knowing about the code.",
            "index.html is the only real page. It has one empty div, and React draws everything "
            "into it.",
            "main.jsx starts React and adds the router, which is why the address changes with a "
            "hash instead of loading a new page.",
            "App.jsx is where the hospital lives. It holds one state object and six actions, and "
            "it is the only place that changes anything.",
            "The pages folder holds four screens. They only display state and call those actions.",
            "And hospital.js is the data structures: four arrays and their functions, with no React "
            "and no imports at all.",
            "That is the rule we followed: pages display, App decides, hospital calculates. It is "
            "also why hospital.js could run in a terminal on its own, without a browser.",
        ],
        "landing": "The data structures are separate from the interface. That is why that file has no React in it.",
        "next": "Person 4 will start with the screen that shows all four arrays at once.",
    },
    {
        "n": "4",
        "title": "The dashboard — four arrays on one screen",
        "show": "Dashboard.",
        "lines": [
            "This is the dashboard, and it is four arrays drawn sideways.",
            "The strip across the middle is the patient array. Each cell prints its own index — "
            "zero, one, two — so you are looking at memory slots, not table rows. Green means "
            "waiting in the queue, amber means in a consultation.",
            "The four numbers at the top are counts over those arrays. Waiting is the queue count. "
            "Beds used is a filter over the two-dimensional bed grid.",
            "Below, the ward grids are that grid: four wards, six beds each. And the log at the "
            "bottom records every automated action with its cost, O(1) or O(n).",
            "Nothing here is stored twice. Every panel reads the same arrays.",
        ],
        "landing": "This whole screen is four arrays, drawn sideways.",
        "next": "Person 5 will show why reading one slot is instant, and why finding one is not.",
    },
    {
        "n": "5",
        "title": "Reading a record — O(1) against O(n)",
        "show": "Patients. Search first, then click a row.",
        "lines": [
            "This is the most important difference in the application.",
            "I type a name — ama — and the system reports twenty-four comparisons. It checked all "
            "twenty-four slots, because it did not know where the record was.",
            "Now I clear the search and click a row instead. This panel shows the actual line of "
            "code: const p equals patients[7]. Zero comparisons.",
            "Same record. The difference is that this time we knew the slot.",
            "When you know the index, the computer calculates the address and goes straight there. "
            "That is O(1). When you only know a name, it has to walk. That is O(n).",
            "And that is the honest trade-off of an array: instant if you know where to look, "
            "linear if you do not.",
        ],
        "landing": "Same record — the difference is whether you know the slot.",
        "next": "Person 6 will show what happens when the array has to change shape.",
    },
    {
        "n": "6",
        "title": "Changing a record — append against archive",
        "show": "Patients. Register a patient, then archive one near the top.",
        "lines": [
            "Now the array changes shape.",
            "I register a patient. The toast says pushed at patients[24], and that is O(1), "
            "because the new record goes past the last used slot. Nothing else moves.",
            "But watch what happens when I remove a record from the middle. The toast reports "
            "twenty-two records shifted left. Every record after the gap moved one slot to close "
            "it. That is the O(n).",
            "This is also why we keep two numbers for every patient. The record number, 1001 and "
            "so on, never changes. The index is only a live position, and it shifts when someone "
            "is archived.",
            "So growing at the end is free. Cutting in the middle is not.",
        ],
        "landing": "Growing at the end is free. Cutting in the middle is not.",
        "next": "Person 7 will show a queue that avoids that shifting completely.",
    },
    {
        "n": "7",
        "title": "The queue — a circular array",
        "show": "Appointments. Book one ticket, then call next.",
        "lines": [
            "This is the appointment queue, and it is a circular array of twelve slots.",
            "Front and rear are not lists. They are two integers pointing into the same array.",
            "When I book a ticket, rear moves one slot to the right. Nothing else changes. When I "
            "call the next patient, front moves one slot, and the count drops by one. Still "
            "nothing else changes.",
            "And when rear reaches the end, it wraps back to slot zero, because of the modulo "
            "operator. That is the whole trick. The ring reuses the space at the front instead of "
            "growing forever.",
            "Above you see the physical slots. Below, the same tickets in logical order, read from "
            "front to rear and wrapping when needed.",
            "A plain array queue would shift everybody on every removal. A ring just moves two "
            "numbers.",
        ],
        "landing": "A plain array queue shifts everybody. A ring moves two numbers.",
        "next": "Person 8 will show the one case where we deliberately give that up.",
    },
    {
        "n": "8",
        "title": "Triage — the one place we pay O(n)",
        "show": "Appointments. Pick the chest-pain reason, then Insert by severity.",
        "lines": [
            "There is one place where we deliberately give up constant time.",
            "The reason for the visit sets a triage level. Chest pain is an emergency. A check-up "
            "is normal.",
            "When I press insert by severity, the system rebuilds the ring so the critical case is "
            "near the front. The toast reports how many tickets were displaced. That is the O(n) "
            "we pay.",
            "Why pay it? Because a first-come-first-served line could put an emergency behind "
            "eleven routine cases. For a hospital, that is the wrong order.",
            "So enqueue and dequeue stay constant. This one operation costs O(n), and we only pay "
            "it when the line has to be reordered for a critical patient.",
        ],
        "landing": "We pay O(n) only when the line has to be reordered for a critical case.",
        "next": "Person 9 will let you break the array yourself.",
    },
    {
        "n": "9",
        "title": "The Lab — break it and watch",
        "show": "Array Lab. Read, delete, insert, search — in that order.",
        "lines": [
            "This is the Array Lab. It is a separate array — eight names — so you can break it "
            "without touching the hospital.",
            "Watch the read. Index six: one cell lights up, and the log says one jump. No other "
            "slot was touched.",
            "Now delete the first one. Nine elements shift left to close the gap. That is the "
            "O(n), and it is not a metaphor — they physically moved.",
            "Insert in the middle, and seven elements shift right to open the space.",
            "Search for Kojo, and it takes seven comparisons, because it checks slot zero, then "
            "one, then two, until it finds it.",
            "The other pages describe the cost. This one charges it.",
        ],
        "landing": "The other pages describe the cost. This one charges it.",
        "next": "Person 10 will let the whole hospital run, and close.",
    },
    {
        "n": "10",
        "title": "Autopilot, summary, close",
        "show": "Dashboard. Press Autopilot, then stop it before the summary.",
        "lines": [
            "Finally, the whole hospital, running itself.",
            "I press autopilot. Every two and a half seconds, one cycle runs: a consultation "
            "finishes and the room frees, the next ticket is dequeued from the front of the ring, "
            "and if the case was an emergency, the patient is written into the first free bed. "
            "Every line in the log shows what that move cost.",
            "So what did we build? Four arrays, six operations, and one honest trade-off.",
            "Reading a known slot is constant. Appending is constant. Inserting, deleting and "
            "searching are linear. And we count the moves so you can see it.",
            "We did not add sorting, a database, or undo — undo belongs to the stack group.",
            "We chose the array because a hospital reads far more than it reshapes.",
            "Thank you. We are happy to take questions, and each of us can speak to their part.",
        ],
        "landing": "Arrays are fast to read and expensive to reshape. That trade-off is our project.",
        "next": "Open the floor for questions.",
    },
]

for s in speakers:
    doc.add_heading(f"Person {s['n']} — {s['title']}", level=2)
    para("Show: " + s["show"], size=9.5, italic=True, color=GREY, space_after=8)

    for line in s["lines"]:
        script(line)

    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.5)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(s["landing"])
    r.bold = True
    r.italic = True

    para("Then: " + s["next"], size=9.5, italic=True, color=GREY, space_after=4)
    rule()

# ============================================================
# BEFORE YOU START
# ============================================================
doc.add_page_break()
doc.add_heading("Before you are called", level=1)

for text in [
    "Start the server while the group before you is still presenting, so the app is already "
    "open when your name is called.",
    "Press the reset arrow on the Dashboard. It puts the hospital back into the seeded state, "
    "so every speaker sees the same numbers they rehearsed.",
    "Put the browser in full screen and leave the zoom at one hundred percent. Close anything "
    "that can pop up a notification.",
    "Decide who holds the mouse. Person 5 owns it through to Person 6, Person 7 takes it for "
    "blocks 7 and 8, and Person 10 takes it back. Hand it over visibly.",
    "Every speaker says their landing line. If a block runs long, drop sentences — never the "
    "landing line, and never the numbers.",
]:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(6)
    p.add_run(text)

doc.add_heading("If something goes wrong", level=1)

for text in [
    "Someone is missing: Person 2's three costs can be read by Person 1; Person 6's archive can "
    "be done by Person 5; Person 8's insert can be done by Person 7; if Person 9 is missing, "
    "skip the Lab and give the time to Person 10.",
    "The page refreshes: the app reseeds. Start again from Person 4, not from the top.",
    "The queue is full: press the reset arrow, then continue.",
    "The server stopped: run npm run dev again. Never open index.html directly from the folder — "
    "it will not run.",
    "The font looks plain: the venue Wi-Fi dropped. The layout still works. Keep going.",
]:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(6)
    p.add_run(text)

doc.add_heading("The five numbers to remember", level=1)
para(
    "If you remember nothing else, remember these. They are the spine of the presentation.",
    size=10, italic=True, color=GREY, space_after=8,
)

for text in [
    "Zero — the number of comparisons when you read patients[7].",
    "Twenty-four — the number of comparisons to find a name in twenty-four records.",
    "Nine — the number of records that shift left when you delete slot zero in the Lab.",
    "Twelve — the capacity of the queue, and the point where rear wraps back to zero.",
    "Two — the number of integers it takes to run that queue: front and rear.",
]:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text)
    r.font.size = Pt(11)

para(
    "Check one thing before printing: this document says Group 16, taken from the repository "
    "name dsgroup16. If your official group number is different, change it on this page and in "
    "Person 1's first line.",
    size=8.5, italic=True, color=GREY, before=10, space_after=0,
)

doc.save("PRESENTATION_SCRIPT.docx")
print("saved PRESENTATION_SCRIPT.docx")
