"""Builds PRESENTATION_SCRIPT.docx — a read-aloud script, one page per speaker.

Person 1 explains the whole structure and the code. Everyone else takes one
small slice of the app: Dashboard (4), Patients (2), Array Lab (1),
Appointments (2).
"""

import re

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

TEAL = RGBColor(0x0F, 0x76, 0x6E)
DARK = RGBColor(0x11, 0x18, 0x27)
GREY = RGBColor(0x6B, 0x72, 0x80)
LIGHT = RGBColor(0x9C, 0xA3, 0xAF)

doc = Document()

# ---------- page ----------
sec = doc.sections[0]
sec.page_width = Cm(21.0)
sec.page_height = Cm(29.7)
sec.top_margin = Cm(2.0)
sec.bottom_margin = Cm(1.8)
sec.left_margin = Cm(2.3)
sec.right_margin = Cm(2.3)

# ---------- styles ----------
normal = doc.styles["Normal"]
normal.font.name = "Calibri"
normal.font.size = Pt(11)
normal.font.color.rgb = DARK
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.line_spacing = 1.25

for name, size, color, before, after in [
    ("Heading 1", 20, TEAL, 0, 8),
    ("Heading 2", 16, DARK, 0, 2),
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


# ---------- helpers ----------
def shade(cell, color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), color)
    tcPr.append(shd)


def add_rich(p, text, size, color=None, italic=False, base_bold=False):
    """Supports **bold** inside the text."""
    for i, part in enumerate(text.split("**")):
        if not part:
            continue
        r = p.add_run(part)
        r.font.size = Pt(size)
        r.italic = italic
        r.bold = base_bold or (i % 2 == 1)
        if color:
            r.font.color.rgb = color
    return p


def para(text="", size=11, bold=False, italic=False, color=None,
         space_after=6, before=None, indent=None, align=None, spacing=None):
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
    add_rich(p, text, size, color=color, italic=italic, base_bold=bold)
    return p


def say(text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.55)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.line_spacing = 1.3
    add_rich(p, text, 11.0)
    return p


def stage(text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.55)
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(5)
    r = p.add_run("▸  ")
    r.font.size = Pt(8.5)
    r.font.color.rgb = TEAL
    r2 = p.add_run(text)
    r2.font.size = Pt(9)
    r2.italic = True
    r2.font.color.rgb = GREY
    return p


def rule(color="E5E7EB", space_after=8):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "4")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), color)
    pBdr.append(bottom)
    pPr.append(pBdr)


def landing_box(text):
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = t.rows[0].cells[0]
    shade(cell, "F0FDFA")
    cell.paragraphs[0].text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(7)
    p.paragraph_format.space_after = Pt(7)
    r = p.add_run("LANDING LINE   ")
    r.bold = True
    r.font.size = Pt(7.5)
    r.font.color.rgb = TEAL
    r2 = p.add_run("“" + text + "”")
    r2.bold = True
    r2.font.size = Pt(11.0)
    r2.font.color.rgb = DARK
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def footer_page_numbers():
    p = sec.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("MediTrack · Group 16 · ")
    run.font.size = Pt(8)
    run.font.color.rgb = LIGHT
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    r = OxmlElement("w:r")
    t = OxmlElement("w:t")
    t.text = "1"
    r.append(t)
    fld.append(r)
    p._p.append(fld)


footer_page_numbers()


def words(text):
    return len(re.sub(r"\*\*", "", text).split())


def human_time(seconds):
    seconds = int(round(seconds / 5.0) * 5)
    m, s = divmod(seconds, 60)
    if m and s:
        return f"{m} min {s} s"
    if m:
        return f"{m} min"
    return f"{s} s"


# ============================================================
# SPEAKERS
# ============================================================
blocks = [
    {
        "n": 1,
        "title": "The whole system, and where the code lives",
        "covers": "What we built, the four arrays, the five files, and the rule that connects them",
        "show": "Title slide, then the Dashboard behind you. Keep your hands off the mouse until the code.",
        "items": [
            ("say", "Good morning. We're Group 16, and the data structure we were given is the array."),
            ("say", "I'll start with the whole picture, because everything after me is a close-up of "
                    "one part of it. MediTrack is a hospital system where everything you can see is stored "
                    "in an array. Not a database. Not a hash table. An array."),
            ("say", "Four of them. The patient records are one array — **twenty-four patients** in slots "
                    "zero to twenty-three. The appointment line is one array of **twelve slots**, used as "
                    "a circle. The ward beds are a two-dimensional array — **four wards, six beds each**, "
                    "twenty-four beds. And the consulting rooms are an array of three."),
            ("say", "That's the entire data model. Four arrays. When you see a number on that screen, "
                    "somebody counted it out of one of those four."),
            ("do", "Open the editor on the file tree. Leave it there for the next few lines."),
            ("say", "Now the code. This is what makes it a data structures project. Five files matter."),
            ("say", "**index.html** is the only real page — one empty div, and React draws everything "
                    "inside it."),
            ("say", "**main.jsx** switches React on and adds the router. That's why the address changes "
                    "with a hash and the page never reloads."),
            ("say", "**App.jsx** is the hospital's memory. One state object, six actions, and it is the "
                    "only file allowed to change anything."),
            ("say", "Then a **pages** folder — four screens: Dashboard, Patients, Appointments, Lab. "
                    "Those files aren't allowed to think. They show what they're given, and they call "
                    "an action."),
            ("say", "And **hospital.js**. This is the file I want you to remember."),
            ("do", "Open src/hospital.js and scroll slowly through it."),
            ("say", "No React. No imports at all. Four arrays and the functions that touch them — read a "
                    "slot, append, archive, enqueue, dequeue, find a free bed. You could run it in a "
                    "terminal with no browser."),
            ("say", "So here's the rule. **The pages display. App.jsx decides. hospital.js calculates.** "
                    "Which means when I say an operation is O(1), I'm not describing an animation. I'm "
                    "describing a function in that file."),
            ("say", "One last thing. Nothing here is saved. Refresh, and the hospital goes back to its "
                    "seeded state — twenty-four patients, eight waiting, two rooms busy. That's "
                    "deliberate: a demo shouldn't depend on what somebody did to it yesterday."),
        ],
        "landing": "Four arrays, one rule: the pages display, App.jsx decides, hospital.js calculates.",
        "then": "Person 2 will start on the dashboard, where all four arrays show up on one screen.",
        "asked": "“Why no database?” — “The assignment is the data structure. State lives in memory, and a refresh reseeds it so a demo can never start from a broken saved state.”",
    },
    {
        "n": 2,
        "title": "The four numbers at the top",
        "covers": "Stat cards — every number is counted from an array, never stored",
        "show": "Dashboard. Point at the four cards, don't scroll.",
        "items": [
            ("say", "This is the dashboard, and every number on it comes out of the four arrays Person 1 "
                    "just described. Start at the top."),
            ("say", "**Records: twenty-four.** That's patients.length — the slots in use."),
            ("say", "**Waiting: eight.** That's the queue count. Eight people in the ring."),
            ("say", "**In session: two** of the three rooms. Two doctors are with patients."),
            ("say", "**Beds used: six** out of twenty-four."),
            ("say", "Now the part I want you to actually hear. None of these numbers is stored. There is "
                    "no totalPatients variable sitting somewhere being kept up to date. Every time this "
                    "screen draws, it counts."),
            ("say", "Beds used is the clearest one. To get that six, the code lays the bed grid out flat "
                    "and counts the cells that have a patient in them. Twenty-four cells, six occupied."),
            ("say", "It's the whiteboard at the ward entrance. Nobody writes 'six beds full' in a "
                    "separate book — the nurse looks at the beds and counts."),
            ("say", "So the dashboard isn't a summary somebody typed in. It's a question we ask the arrays "
                    "every time you look at them."),
        ],
        "landing": "None of these numbers is stored. They're counted, every time you look.",
        "then": "Person 3 will show you the array itself, laid out in a strip.",
        "asked": "“Isn't counting slow?” — “It's one pass over twenty-four cells, and it happens once per redraw. For this size, clarity is worth more than caching a total.”",
    },
    {
        "n": 3,
        "title": "The strip — the array, drawn sideways",
        "covers": "patients[] on screen: index labels, colour meaning, direct access",
        "show": "Dashboard. Scroll to patients[] and move the strip sideways.",
        "items": [
            ("say", "This strip is the clearest picture of an array in the whole app. Scroll it sideways."),
            ("say", "Every box is one slot, and the small number in the corner is the index — zero, one, "
                    "two, three. Not a row number. The **position**."),
            ("say", "Twenty-four boxes, zero to twenty-three. That's patients[], drawn sideways."),
            ("say", "The colours are the queue talking. Green: this patient is in the appointment ring. "
                    "Amber: they're in a consultation right now. White: they're in the records, but not in "
                    "the hospital today."),
            ("do", "Hover two boxes slowly so the name and diagnosis tooltip appears."),
            ("say", "Hover any box and you get the name and the diagnosis. We didn't search for that. We "
                    "already knew the slot, because the strip is drawn in slot order. Box seven is "
                    "patients[7]."),
            ("say", "Think of the lockers in a school corridor. Every locker has a number painted on it. "
                    "If somebody says 'go to locker seven', you don't open one to six first. You walk to "
                    "seven."),
            ("say", "That's why the index is printed on the box. An array isn't a list you read from the "
                    "top. It's a row of numbered slots you can jump into."),
        ],
        "landing": "Box seven is patients[7]. You don't look for it — you already know where it is.",
        "then": "Person 4 will show you the second dimension: the ward beds.",
        "asked": "“Is the strip a table?” — “No. It's the array rendered in slot order. The number in the corner is the index, not a row number.”",
    },
    {
        "n": 4,
        "title": "The bed grid — two dimensions",
        "covers": "beds[4][6], direct cell access versus scanning for a free bed",
        "show": "Dashboard. Scroll to Ward beds.",
        "items": [
            ("say", "Down here is the part people don't expect: a two-dimensional array."),
            ("say", "Four wards, six beds each. In code it's **beds[row][column]**. The row picks the "
                    "ward, the column picks the bed inside it. Ward A is row zero, so its beds are "
                    "beds[0][0] up to beds[0][5]. Ward B is row one, and so on."),
            ("say", "Red means occupied, green means free. Six red right now."),
            ("say", "And this is where the two kinds of access split apart."),
            ("say", "If a nurse says 'take this patient to B3', that's one instruction: **beds[1][2]**. "
                    "Straight there. O(1). We don't walk the ward — we calculate the cell."),
            ("say", "But if a patient arrives and nobody has picked a bed, the system has to find one. To "
                    "do that it walks the grid — all six beds in row zero, then all six in row one — until "
                    "it hits an empty cell. Twenty-four cells in the worst case. That's the O(4×6) you see "
                    "in the log."),
            ("say", "Same grid. Two completely different prices, depending on whether you know where "
                    "you're going."),
            ("say", "It's a seating chart. 'Third row, second seat' — you go straight there. 'Find me an "
                    "empty seat' — you scan the room."),
        ],
        "landing": "beds[1][2] is one jump. 'Find a free bed' is a walk.",
        "then": "Person 5 will show the rooms, and the log that prices every move.",
        "asked": "“Why not keep a list of free beds?” — “You could, and that's a good improvement. We kept the grid so the scan is visible, because that scan is the lesson.”",
    },
    {
        "n": 5,
        "title": "The rooms, and the log that prices everything",
        "covers": "rooms[] of 3, one Step, the automation log",
        "show": "Dashboard. Rooms first, then press Step once, then the log at the bottom.",
        "items": [
            ("say", "Three consultation rooms — an array of three. Each element holds a doctor, a status "
                    "and, if somebody's inside, a ticket."),
            ("say", "Two are busy. Room 102 is idle, waiting."),
            ("say", "Watch this room. It's at sixty-eight percent."),
            ("do", "Press Step once. Let the animation finish before you talk."),
            ("say", "One tick. The bar adds thirty-four — sixty-eight plus thirty-four is over a hundred, "
                    "so that consultation is finished. And before you can blink, the room takes the next "
                    "ticket off the front of the ring. It doesn't even stay empty for a tick."),
            ("do", "Scroll to the automation log."),
            ("say", "Now look at the log. 'Consultation finished.' 'Called APT-1041 to Room 101.' And on "
                    "the right of every line, the price: O(1) for that dequeue."),
            ("say", "Every line in this log carries its own cost. That's deliberate. We didn't want to "
                    "stand here and claim things are fast. The app charges itself for every move and "
                    "prints the receipt."),
            ("say", "And if the patient who just finished was an emergency, something else happens — they "
                    "get written straight into the first free bed. That line says O(4×6), because the "
                    "system had to search the grid for it."),
            ("say", "So when somebody asks 'how do you know it's O(1)?' — you don't take our word for it. "
                    "You read the log."),
            ("do", "Press the reset arrow before you sit down, so Person 6 starts from the seeded numbers."),
        ],
        "landing": "Every operation pays its own price, and the log prints the receipt.",
        "then": "Person 6 will move to patient records, where the difference gets personal.",
        "asked": "“Does the log prove the complexity?” — “It reports the work actually done on this data. The complexity class is the general claim; the log is the evidence for this run.”",
    },
    {
        "n": 6,
        "title": "Patients — finding a name versus reading a slot",
        "covers": "Linear search at 24 comparisons, then direct access at zero",
        "show": "Patients. Search first, then clear and click a row.",
        "items": [
            ("say", "Person 1 said reading a slot is instant. This screen shows why that matters, because "
                    "there are two ways to get a patient and they cost completely different things."),
            ("say", "First way: I know a name, not a position."),
            ("do", "Type “ama” slowly, one letter at a time."),
            ("say", "**Twenty-four comparisons.** It looked at every record, because 'ama' could be "
                    "anywhere — slot zero, slot nineteen, the last slot. There's no order by name, so "
                    "there's no shortcut. That's linear search, and it isn't badly written. It's the "
                    "honest cost of an unsorted array."),
            ("say", "It found one match — and it still checked the other twenty-three, because it can't "
                    "know there isn't a second Ama further down."),
            ("do", "Clear the search, then click the row in slot 7."),
            ("say", "Now the second way. I clear the search, and I click this row. Row seven."),
            ("say", "Look at the black box: **const p = patients[7]**. Zero comparisons."),
            ("say", "Same patient. Same record. The only difference is that this time we knew the slot."),
            ("say", "When you know the index, the computer does one piece of arithmetic — start of the "
                    "array, plus seven times the size of one record — and it's there. It never touches "
                    "slot six or slot eight."),
            ("say", "It's knowing someone's seat number at a stadium versus walking every row shouting "
                    "their name. Same person. Very different afternoon."),
        ],
        "landing": "Twenty-four comparisons to find a name. Zero to read a slot. Same record.",
        "then": "Person 7 will show what happens when the array has to change shape.",
        "asked": "“Why not binary search?” — “It needs sorted data. Sorting costs O(n log n), and every append would break the order — we'd lose the O(1) append.”",
    },
    {
        "n": 7,
        "title": "Patients — append is cheap, archive is not",
        "covers": "Register a patient at patients[24], then archive a row near the top",
        "show": "Patients. Register first, then archive the second row.",
        "items": [
            ("say", "Reading is one half. Now the array has to change — and this is where arrays get "
                    "expensive."),
            ("do", "Type a name in Register a patient and submit."),
            ("say", "New patient. The toast says 'pushed at patients[24]'. The array had twenty-four "
                    "records, so the new one goes into the next empty slot. Nothing moved. One write. "
                    "**O(1)**."),
            ("say", "That's why we append. Growing at the end is basically free."),
            ("do", "Click the bin on the second row, slot 1."),
            ("say", "Now I'll archive somebody near the top. Second row, bin icon."),
            ("say", "**Twenty-three records shifted left.**"),
            ("say", "Think about what that means. Twenty-three records each moved one slot to the left, "
                    "because slot one is now empty and an array cannot have a hole in the middle. The "
                    "record that was in slot two is now in slot one. Slot three is now two. All the way "
                    "down."),
            ("say", "That's the O(n). And it's not a metaphor — the toast is reporting the loop that "
                    "actually ran."),
            ("do", "Point at the Slot column, then the Record column."),
            ("say", "This is also why the table has two numbers on the left. [0], [1], [2] is the slot — "
                    "and it's temporary. It changes when somebody is archived. 1001, 1002 is the record "
                    "number — and that one is permanent. That's the patient's identity."),
            ("say", "The slot is where they sit today. The record number is who they are."),
            ("say", "It's a bench. Somebody stands up from the middle, and everyone to their right "
                    "shuffles along. The person at the end didn't change — but their position did."),
        ],
        "landing": "Adding at the end is free. Cutting in the middle costs twenty-three moves.",
        "then": "Person 8 will take you to the Lab, where you can break the array yourself.",
        "asked": "“Why not leave a hole?” — “Holes waste slots and break the index-to-record mapping. Real systems archive the record and keep the array dense.”",
    },
    {
        "n": 8,
        "title": "Array Lab — break it and watch the cost",
        "covers": "Read, delete, insert, search — each one charged in front of you",
        "show": "Array Lab. Do the four operations in this order.",
        "items": [
            ("say", "Everything so far has been the hospital. This page is the crash-test dummy."),
            ("say", "It's a separate array — eight names, twelve slots — and it touches nothing. Delete "
                    "the wrong thing here and the patients don't notice. That's the point: an examiner "
                    "can push any index they like without wrecking the demo."),
            ("do", "Index 6, then Read arr[i]."),
            ("say", "Read index six. One box lights up, and the log says one jump. Nothing else was "
                    "touched — and notice it didn't dim the other boxes to check them, because there was "
                    "nothing to check."),
            ("do", "Index 0, then Delete at index."),
            ("say", "Delete the first one. **Seven elements shifted left.** Seven, because there were "
                    "eight, and the one at the front left, so everything behind it moved up one."),
            ("do", "Value “Selina”, index 1, then Insert at index."),
            ("say", "Insert at index one. Seven shifted right this time, to open a gap. Same price, "
                    "opposite direction."),
            ("do", "Value “Kojo”, then Search by value."),
            ("say", "Search Kojo. **Seven comparisons.** It read slots zero to six and stopped, because "
                    "Kojo is in six. Search Abena and it would be eight, because she's at the end. Worst "
                    "case is the whole array."),
            ("say", "And that's the point of the page. On the other screens we tell you the cost. Here, "
                    "the page charges you for it, in front of you, with a number you can check by "
                    "counting the boxes."),
        ],
        "landing": "The other pages describe the cost. This one charges it.",
        "then": "Person 9 will show the one array we deliberately bent into a circle.",
        "asked": "“Why a separate array?” — “So anyone can push any index without damaging the demo, and so the structure is shown with nothing else attached to it.”",
    },
    {
        "n": 9,
        "title": "Appointments — the circular array",
        "covers": "front and rear, enqueue, dequeue, and the wrap from 11 to 0",
        "show": "Appointments. Book once, call next, then book three more times.",
        "items": [
            ("say", "Now the appointment line — and this is the one place where a plain array would be a "
                    "bad choice, so we changed the shape instead of the structure."),
            ("say", "Twelve slots. Eight tickets in them."),
            ("do", "Point at the front and rear labels under the ring."),
            ("say", "Those two labels are the whole trick. Front and rear aren't lists. They're two "
                    "integers."),
            ("do", "Press Enqueue at rear once."),
            ("say", "I book a ticket. Rear moves one slot right. That's it. Nothing else in the array "
                    "moved, because nothing needed to."),
            ("do", "Press Call next."),
            ("say", "Call next. Front moves one slot right, the count drops by one, and that slot empties. "
                    "Still nothing shifted."),
            ("say", "Compare that with Person 7's archive. There, removing from the front moved "
                    "twenty-three records. Here, removing from the front moves two numbers. That's the "
                    "entire reason for the circle."),
            ("do", "Press Enqueue at rear three more times, slowly, so the room can watch the rear pointer."),
            ("say", "And when rear reaches slot eleven, it doesn't stop. Watch — ten, eleven, zero. It "
                    "wraps, because of the modulo: rear equals rear plus one, mod twelve. Eleven plus one "
                    "is twelve. Twelve mod twelve is zero."),
            ("say", "It's a trotro station. The queue moves forward, the mate fills the next seat, and "
                    "when the last person boards, the front of the line is free again — so the next person "
                    "stands there. The space gets reused. Nobody builds a longer queue."),
            ("do", "Scroll to Logical order."),
            ("say", "Above is the physical truth — twelve slots, some full, some empty, two numbers "
                    "pointing into them. Below is the order the patients actually experience, read from "
                    "the front and wrapping at twelve. One array, two views."),
            ("say", "And when it's full, it refuses. Twelve is twelve. It won't quietly write past the "
                    "end, because writing past the end of an array is how you corrupt memory."),
        ],
        "landing": "A plain queue shifts everybody. A ring moves two numbers.",
        "then": "Person 10 will show the one time we deliberately pay O(n) — and then close.",
        "asked": "“Why only twelve slots?” — “A fixed capacity means bounded memory and constant work. When it's full the app refuses the booking instead of writing past the array.”",
    },
    {
        "n": 10,
        "title": "Triage, autopilot, and the close",
        "covers": "Priority insert, then let the hospital run, then the summary",
        "show": "Appointments first, then the Dashboard.",
        "items": [
            ("say", "One last thing, and it's the exception we promised to be honest about."),
            ("do", "Choose “Chest pain / shortness of breath”, then press Insert by severity."),
            ("say", "A man walks in with chest pain. He should not be behind eleven routine check-ups. So "
                    "we don't put him at the rear — we insert him by severity."),
            ("say", "The toast tells you how many tickets moved. Right now it's **eleven** — every one of "
                    "them shifted one slot to make room for him. That's the O(n), and it's the only O(n) "
                    "in the queue."),
            ("say", "Why pay it? Because first-come-first-served is a good rule right up until it isn't. "
                    "In a hospital, an emergency jumping the line isn't cheating. It's the correct "
                    "behaviour."),
            ("say", "And we're not hiding it. The button has O(n) printed on it. We'd rather show you the "
                    "price than pretend the queue is perfect."),
            ("do", "Go to the Dashboard and press Autopilot."),
            ("say", "Last thing. I'll let the whole hospital run."),
            ("say", "Every tick: a consultation moves forward thirty-four percent. When it hits a hundred, "
                    "the room empties, the next ticket comes off the front of the ring, and if that case "
                    "was an emergency, the patient is written into the first free bed. You can watch all "
                    "of it in the log, with the price of each move on the right."),
            ("say", "So, to close."),
            ("say", "Four arrays. One rule — the pages display, App.jsx decides, hospital.js calculates."),
            ("say", "Reading a slot you know: constant. Appending: constant. Inserting, deleting, "
                    "searching: linear. And every time, the app counts the work and shows you the number."),
            ("say", "We didn't add a database, or sorting, or undo — undo belongs to the stack group, and "
                    "we won't pretend otherwise. We chose the array because a hospital reads far more than "
                    "it reshapes. And when it does reshape, we can tell you exactly what that cost."),
            ("say", "Thank you. We're happy to take questions, and each of us can speak to the part they "
                    "showed you."),
        ],
        "landing": "Fast to read, expensive to reshape — and we can prove which is which.",
        "then": "Stop the autopilot. Open the floor.",
        "asked": "“What would you add next?” — “A hash index over patients would make search O(1) average, and a priority heap would make triage O(log n).”",
    },
]

# word counts per block, for the run of show
for b in blocks:
    b["words"] = sum(words(t) for kind, t in b["items"] if kind == "say")
    b["secs"] = b["words"] / 2.3

TOTAL_SECS = sum(b["secs"] for b in blocks)

# ============================================================
# COVER
# ============================================================
para("MediTrack", size=34, bold=True, color=TEAL, space_after=0)
para("Presentation script", size=18, color=GREY, space_after=10)
para("A hospital management system built on arrays", size=12, color=DARK, space_after=2)
para("Group 16 · Data Structures · Array (groups 13–18)", size=10, color=GREY, space_after=16)

t = doc.add_table(rows=1, cols=1)
t.alignment = WD_TABLE_ALIGNMENT.CENTER
cell = t.rows[0].cells[0]
shade(cell, "F0FDFA")
cell.paragraphs[0].text = ""
p = cell.paragraphs[0]
p.paragraph_format.space_before = Pt(7)
p.paragraph_format.space_after = Pt(7)
r = p.add_run("How to use this sheet")
r.bold = True
r.font.size = Pt(10)
r.font.color.rgb = TEAL
p2 = cell.add_paragraph()
p2.paragraph_format.space_after = Pt(0)
r = p2.add_run(
    "Each speaker starts on a fresh page. The large paragraphs are the words — say them as they are "
    "written, in your own rhythm. The small grey lines with a ▸ are stage directions: those you "
    "do, you don't read. The bold numbers are the ones the room needs to hear. Every page ends "
    "with one landing line and a handover."
)
r.font.size = Pt(10)
r.italic = True

doc.add_paragraph().paragraph_format.space_after = Pt(0)

# ============================================================
# RUN OF SHOW
# ============================================================
doc.add_heading("Who speaks, and when", level=1)
para(
    f"About {human_time(TOTAL_SECS)} in total at a relaxed pace. Write your name in the second "
    "column before you print.",
    size=10, italic=True, color=GREY, space_after=10,
)

table = doc.add_table(rows=1, cols=4)
table.style = "Table Grid"
hdr = table.rows[0].cells
for i, h in enumerate(["#", "Speaker", "What they cover", "Time"]):
    hdr[i].text = ""
    r = hdr[i].paragraphs[0].add_run(h)
    r.bold = True
    r.font.size = Pt(9.5)
    shade(hdr[i], "CCFBF1")

for b in blocks:
    cells = table.add_row().cells
    vals = [str(b["n"]), "", b["covers"], human_time(b["secs"])]
    for i, val in enumerate(vals):
        cells[i].text = ""
        r = cells[i].paragraphs[0].add_run(val)
        r.font.size = Pt(9.5)
        if i == 0:
            r.bold = True

for row in table.rows:
    row.cells[0].width = Cm(0.9)
    row.cells[1].width = Cm(4.6)
    row.cells[2].width = Cm(9.6)
    row.cells[3].width = Cm(1.9)

para(
    "Person 1 carries the structure and the code; everyone after that takes one small piece of "
    "the app. If you are running late, cut Person 2 or Person 4 — never Person 6, 9 or 10.",
    size=9, italic=True, color=GREY, before=8, space_after=4,
)

# ============================================================
# THE SCRIPT
# ============================================================
doc.add_page_break()
doc.add_heading("The script", level=1)
para(
    "One section each, on a fresh page. Read yours twice out loud before the day, then leave it on the desk "
    "and speak from what you remember.",
    size=10, italic=True, color=GREY, space_after=4,
)

for b in blocks:
    doc.add_page_break()
    doc.add_heading(f"{b['n']}   {b['title']}", level=2)

    # meta line
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run("Name  ")
    r.font.size = Pt(7.5)
    r.bold = True
    r.font.color.rgb = LIGHT
    r2 = p.add_run("_" * 34)
    r2.font.size = Pt(9)
    r2.font.color.rgb = LIGHT
    r3 = p.add_run("     about " + human_time(b["secs"]))
    r3.font.size = Pt(8)
    r3.italic = True
    r3.font.color.rgb = LIGHT

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(10)
    r = p.add_run("On screen   ")
    r.font.size = Pt(7.5)
    r.bold = True
    r.font.color.rgb = TEAL
    r2 = p.add_run(b["show"])
    r2.font.size = Pt(9)
    r2.italic = True
    r2.font.color.rgb = GREY

    for kind, text in b["items"]:
        if kind == "say":
            say(text)
        else:
            stage(text)

    landing_box(b["landing"])

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run("Then   ")
    r.font.size = Pt(7.5)
    r.bold = True
    r.font.color.rgb = TEAL
    r2 = p.add_run(b["then"])
    r2.font.size = Pt(9.5)
    r2.italic = True
    r2.font.color.rgb = GREY

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run("If they ask   ")
    r.font.size = Pt(7.5)
    r.bold = True
    r.font.color.rgb = LIGHT
    r2 = p.add_run(b["asked"])
    r2.font.size = Pt(8.5)
    r2.italic = True
    r2.font.color.rgb = GREY

# ============================================================
# ON THE DAY
# ============================================================
doc.add_page_break()
doc.add_heading("On the day", level=1)

doc.add_heading("Five minutes before", level=2)
for text in [
    "Start the server while the group before you is still presenting — npm run dev — then open the address it prints.",
    "Press the reset arrow on the Dashboard. Everyone then rehearses the same numbers: 24 patients, 8 in the queue, 2 rooms busy.",
    "Full screen, zoom at 100%. Close anything that can pop up a notification.",
    "Never double-click dist/index.html. It will not run — the browser blocks the modules over file://.",
    "Agree who holds the mouse. Person 5 hands to Person 6, Person 6 hands to Person 7, Person 9 takes it back for Person 10. Hand it over visibly.",
]:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(5)
    p.add_run(text).font.size = Pt(10.5)

doc.add_heading("If somebody is missing", level=2)
for text in [
    "Person 2 missing — Person 3 opens with one line: “Every number up here is counted from the arrays, not stored,” then scrolls to the strip.",
    "Person 3 missing — Person 4 starts at the bed grid; the strip can go unshown.",
    "Person 4 missing — Person 5 points at the beds for ten seconds and says “beds[1][2] is one jump, finding a free bed is a walk,” then moves on.",
    "Person 7 missing — Person 6 archives one row after the direct-access moment and reads the shift number off the toast.",
    "Person 8 missing — skip the Lab and give the time to Person 10's live run.",
    "Person 9 missing — Person 10 books two tickets and calls one before doing the triage insert.",
]:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(5)
    p.add_run(text).font.size = Pt(10.5)

doc.add_heading("If you have eleven or twelve", level=2)
para(
    "These ten blocks are the ten-person version. To make room for two more speakers, split at "
    "these points — each half still lands on its own line.",
    size=9.5, italic=True, color=GREY, space_after=6,
)
for text in [
    "**Eleven people** — split Person 6 after the search. Speaker A ends on “Twenty-four comparisons, and it still checked the other twenty-three,” then says “Person 7 will show the other way to reach the same record.” Speaker B opens with “Now I clear the search, and I click a row,” and keeps the direct-access half.",
    "**Twelve people** — also split Person 8. Speaker A does Read and Delete, and ends on “that shifting is the O(n).” Speaker B opens with “Now the other direction — insert at index one,” and does Insert and Search.",
    "After splitting, renumber from that point and fix the two handover lines either side of the split.",
]:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(5)
    add_rich(p, text, 10.5)

doc.add_heading("If the demo misbehaves", level=2)
for text in [
    "Page refreshed, state lost — the app reseeds by itself. Restart from Person 3, not from the top.",
    "Queue full — press the reset arrow on the Dashboard, then continue.",
    "Server stopped — run npm run dev again. Give it five seconds before you click anything.",
    "Fonts look plain — the venue Wi-Fi dropped. The layout still works. Keep going.",
    "A number differs from this script — read the number on screen. The script's numbers are what the seeded data produces; the formula is always length minus the slot minus one.",
]:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(5)
    p.add_run(text).font.size = Pt(10.5)

doc.add_heading("The five numbers", level=2)
para(
    "If the panel remembers nothing else, they should remember these.",
    size=9.5, italic=True, color=GREY, space_after=6,
)
for text in [
    "**0** — comparisons to read patients[7].",
    "**24** — comparisons to find one name among twenty-four records.",
    "**23** — records that shift left when you archive slot 1 after adding one patient.",
    "**7** — elements that move when you delete slot 0 in the Lab's eight-name array.",
    "**12** — the queue capacity, and the number where rear wraps back to 0.",
]:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(5)
    add_rich(p, text, 10.5)

doc.add_heading("Complexity, if someone points at the screen", level=2)
t = doc.add_table(rows=1, cols=3)
t.style = "Table Grid"
h = t.rows[0].cells
for i, v in enumerate(["Operation", "Cost", "Why"]):
    h[i].text = ""
    r = h[i].paragraphs[0].add_run(v)
    r.bold = True
    r.font.size = Pt(9)
    shade(h[i], "CCFBF1")

for op, cost, why in [
    ("patients[i]", "O(1)", "one address calculation"),
    ("patients.push(p)", "O(1)", "write past the last slot"),
    ("patients.splice(i, 1)", "O(n)", "everything after i shifts left"),
    ("search by name", "O(n)", "no order, so it walks"),
    ("queue enqueue / dequeue", "O(1)", "one write, then % 12"),
    ("priority insert", "O(n)", "the ring is rebuilt"),
    ("beds[row][col]", "O(1)", "row × width + column"),
    ("find a free bed", "O(4×6)", "scan the grid"),
]:
    c = t.add_row().cells
    for i, v in enumerate([op, cost, why]):
        c[i].text = ""
        r = c[i].paragraphs[0].add_run(v)
        r.font.size = Pt(9)
        if i == 1:
            r.bold = True

para(
    "This document says Group 16, taken from the repository name dsgroup16. If your official "
    "number is different, change it here and in Person 1's first line.",
    size=8, italic=True, color=LIGHT, before=10, space_after=0,
)

doc.save("PRESENTATION_SCRIPT.docx")
print("saved PRESENTATION_SCRIPT.docx")
print(f"total speaking time ~ {human_time(TOTAL_SECS)}")
for b in blocks:
    print(f"  {b['n']:>2}  {b['words']:>4} words  {human_time(b['secs']):>9}  {b['title']}")
