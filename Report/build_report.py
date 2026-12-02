"""Build the independent Release Watch CSE 3218 project report.

The six screenshots are evidence from the returned Mac build. Their captions
state which screens use Local Demo and which show live GitHub responses.
"""
import json
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


BASE = Path(__file__).resolve().parent
ROOT = BASE.parent
SHOTS = BASE / "screenshots"
EVIDENCE_PATH = BASE / "evidence.json"
BUILD_EVIDENCE_PATH = ROOT / "docs" / "BUILD_EVIDENCE.json"
OUT = BASE / "ReleaseWatch_Project_Report_2207007.docx"

SCREENSHOTS = [
    ("01-sign-in.png", "Sign-in and registration", "The app offers email/password sign-in and a separate Local Demo option."),
    ("02-empty-watchlist.png", "An empty Local Demo watchlist", "Local Demo saves on this device. Offline Samples is off."),
    ("03-add-repository.png", "Adding a repository", "The form shows realm/SwiftLint and the optional display name SwiftLint."),
    ("04-watchlist.png", "A populated watchlist", "Rectangle and SwiftLint show fetched GitHub release versions. This screen uses Local Demo with live GitHub requests."),
    ("05-release-detail.png", "SwiftLint release details", "The screen shows release 0.65.1, its date, read state and notes, fetched through live GitHub lookup."),
    ("06-account-menu.png", "The Local Demo account menu", "The menu identifies local storage and offers Leave Local Demo; it is not a Firebase account screen."),
]

evidence = json.loads(EVIDENCE_PATH.read_text(encoding="utf-8"))
build_evidence = json.loads(BUILD_EVIDENCE_PATH.read_text(encoding="utf-8"))
if not evidence.get("xcode_build_verified") or build_evidence.get("build_result") != "BUILD SUCCEEDED":
    raise SystemExit("The returned simulator build is not marked as verified.")
if evidence.get("firebase_verified"):
    raise SystemExit("Update the report before marking native Firebase verification as complete.")
if not evidence.get("backend_rest_verified") or evidence.get("native_firebase_boundary") is None:
    raise SystemExit("The Firebase evidence boundary is incomplete.")
test_count = build_evidence["swift_tests"]["passed"]
test_failures = build_evidence["swift_tests"]["failed"]
simulator_sdk = build_evidence["simulator_sdk"].replace(".sdk", "")
xcode_build = build_evidence["xcode_build"]
firebase_version = build_evidence["firebase_version"]
missing = [name for name, _, _ in SCREENSHOTS if not (SHOTS / name).is_file()]
if missing:
    raise SystemExit("Required returned screenshots are missing: " + ", ".join(missing))


doc = Document()
section = doc.sections[0]
section.page_width = Inches(8.27)
section.page_height = Inches(11.69)
section.top_margin = Inches(0.88)
section.bottom_margin = Inches(0.82)
section.left_margin = Inches(0.9)
section.right_margin = Inches(0.9)
section.header_distance = Inches(0.42)
section.footer_distance = Inches(0.42)

for name in ("Normal", "Title", "Subtitle", "Heading 1", "Heading 2", "Caption", "List Bullet", "List Number"):
    style = doc.styles[name]
    style.font.name = "Times New Roman"
    style.font.color.rgb = RGBColor(0, 0, 0)
    fonts = style._element.get_or_add_rPr().rFonts
    for attr in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
        fonts.attrib.pop(qn("w:" + attr), None)
    for attr in ("ascii", "hAnsi", "eastAsia", "cs"):
        fonts.set(qn("w:" + attr), "Times New Roman")

normal = doc.styles["Normal"]
normal.font.size = Pt(12)
normal.paragraph_format.line_spacing = 1.08
normal.paragraph_format.space_after = Pt(7)
normal.paragraph_format.widow_control = True
for name, size in (("Heading 1", 15), ("Heading 2", 13)):
    style = doc.styles[name]
    style.font.size = Pt(size)
    style.font.bold = True
    style.paragraph_format.space_before = Pt(9)
    style.paragraph_format.space_after = Pt(5)
    style.paragraph_format.keep_with_next = True
for name in ("List Bullet", "List Number"):
    doc.styles[name].font.size = Pt(12)
    doc.styles[name].paragraph_format.space_after = Pt(4)

# Keep a plain page number in the footer.
footer = section.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.LEFT
footer.paragraph_format.space_before = Pt(0)
footer.paragraph_format.space_after = Pt(0)
run = footer.add_run("Page ")
run.font.name = "Times New Roman"
run.font.size = Pt(9)
field = OxmlElement("w:fldSimple")
field.set(qn("w:instr"), "PAGE")
footer._p.append(field)


def paragraph(text="", bold=False, italic=False, align=None, keep=False):
    item = doc.add_paragraph()
    if align is not None:
        item.alignment = align
    item.paragraph_format.keep_together = keep
    for index, part in enumerate(text.split("`")):
        run = item.add_run(part)
        run.bold = bold
        run.italic = italic
        if index % 2:
            run.font.name = "Consolas"
            run.font.size = Pt(10)
    return item


def heading(text, level=1):
    return doc.add_heading(text, level=level)


def bullets(items):
    for text in items:
        doc.add_paragraph(text, style="List Bullet")


def numbered(items):
    for title, detail in items:
        item = doc.add_paragraph(style="List Number")
        item.paragraph_format.keep_together = True
        item.add_run(title + " — ").bold = True
        item.add_run(detail)


def no_table_borders(table):
    tbl_pr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        border = OxmlElement(f"w:{edge}")
        border.set(qn("w:val"), "nil")
        borders.append(border)
    tbl_pr.append(borders)


def simple_table(headers, rows, widths):
    table = doc.add_table(rows=1, cols=len(headers))
    table.autofit = False
    table.style = "Table Grid"
    for col, text in enumerate(headers):
        table.rows[0].cells[col].text = text
    for values in rows:
        cells = table.add_row().cells
        for col, text in enumerate(values):
            cells[col].text = text
    for row in table.rows:
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for col, cell in enumerate(row.cells):
            cell.width = Inches(widths[col])
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for item in cell.paragraphs:
                item.paragraph_format.space_before = Pt(3)
                item.paragraph_format.space_after = Pt(3)
                item.paragraph_format.line_spacing = 1.0
                for text_run in item.runs:
                    text_run.font.name = "Times New Roman"
                    text_run.font.size = Pt(10.5)
    return table


def remove_table_borders(table):
    no_table_borders(table)


def screenshot_pair(first_index, records):
    table = doc.add_table(rows=2, cols=2)
    table.autofit = False
    remove_table_borders(table)
    for col, (name, title, _note) in enumerate(records):
        image_cell = table.cell(0, col)
        caption_cell = table.cell(1, col)
        image_cell.width = Inches(3.18)
        caption_cell.width = Inches(3.18)
        image_cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        picture_paragraph = image_cell.paragraphs[0]
        picture_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        picture_paragraph.paragraph_format.space_after = Pt(2)
        picture_paragraph.paragraph_format.keep_together = True
        picture_paragraph.add_run().add_picture(str(SHOTS / name), width=Inches(2.80))
        caption = caption_cell.paragraphs[0]
        caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
        caption.paragraph_format.space_before = Pt(0)
        caption.paragraph_format.space_after = Pt(0)
        caption.paragraph_format.keep_together = True
        text_run = caption.add_run(f"Figure {first_index + col}. {title}")
        text_run.italic = True
        text_run.font.name = "Times New Roman"
        text_run.font.size = Pt(10)
    for row in table.rows:
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))


def page_break():
    doc.add_page_break()


# A standalone cover; the following content pages keep the compact layout.
for index, (text, size, bold, gap) in enumerate([
    ("Khulna University of Engineering & Technology", 12, True, 6),
    ("Department of Computer Science and Engineering", 11, False, 6),
    ("CSE 3218: Mobile Computing Laboratory", 11, False, 36),
    ("Release Watch", 30, True, 12),
    ("A personal watchlist for public GitHub releases", 14, False, 36),
    ("Project report", 12, True, 16),
    ("Md Fahim Hossen\nRoll 2207007\nGroup A1", 12, False, 30),
    ("Submitted to", 11, False, 8),
    ("Mr. Md. Repon Islam, Assistant Professor", 12, False, 6),
    ("Ms. Most. Kaniz Fatema Isha, Lecturer", 12, False, 30),
    ("2 December 2026", 12, False, 0),
]):
    item = paragraph(text, bold=bold, align=WD_ALIGN_PARAGRAPH.CENTER)
    item.paragraph_format.space_after = Pt(gap)
    if index == 0:
        item.paragraph_format.space_before = Pt(24)
    for run in item.runs:
        run.font.size = Pt(size)
page_break()

# Page 2: the problem and the app's own task flow.
heading("Purpose and use")
paragraph(
    "Release Watch brings the latest published stable release for a small set of public GitHub repositories into one iPhone watchlist. "
    "It keeps a read marker for each repository so a user can see whether the latest release has already been marked as read."
)
heading("Follow → Fetch → Read → Remember", 2)
numbered([
    ("Follow", "Add a public owner/repository pair or supported GitHub URL. An optional display name makes the list easier to scan."),
    ("Fetch", "The app requests GitHub's latest-release endpoint and decodes its release ID, tag, notes, publication date and URL."),
    ("Read", "Open the release details, follow its safe GitHub link if needed, and mark the displayed release read or unread."),
    ("Remember", "A successful Firestore session saves the follow and last-read release ID under the signed-in user's UID."),
])
heading("Three clearly separated modes", 2)
bullets([
    "Firebase account: email/password sign-in and an account-scoped cloud watchlist, when the app's own Firebase configuration is available.",
    "Local Demo: a separate on-device JSON watchlist. It does not sign in to Firebase or prove cloud persistence.",
    "Offline Samples: an optional Local Demo setting using bundled release snapshots. Sample data is labelled and is not a live check.",
])
heading("Scope", 2)
paragraph(
    "The app targets iPhone on iOS 16 and follows the latest published stable release only. It does not install software, modify repositories, "
    "poll in the background, send push notifications or display full release history. The public GitHub API is unauthenticated, so its request allowance can be shared across a lab network."
)
page_break()

# Page 3: actual first screens.
heading("Starting a watchlist")
paragraph(
    "Figure 1 shows the sign-in and registration interface. Figure 2 shows the empty watchlist after choosing Local Demo; Offline Samples is off."
)
screenshot_pair(1, SCREENSHOTS[:2])
heading("Choosing a session", 2)
paragraph("`FirebaseSetup` checks for the app's configuration before email/password sign-in is enabled. `AuthViewModel` publishes the current session. `AppRootView` uses that session to show either the sign-in interface or the watchlist. Local Demo follows a separate path and never silently replaces a failed cloud login.")
page_break()

# Page 4: adding and then following live releases.
heading("Adding and following repositories")
paragraph(
    "The add form accepts a repository and optional display name. The populated list shows two repositories after live GitHub lookups. "
    "These screenshots use Local Demo for storage; the release requests are live GitHub requests, not Firebase operations."
)
screenshot_pair(3, SCREENSHOTS[2:4])
heading("What happens when Save is pressed", 2)
paragraph("`RepositoryID` validates and normalizes the input. `WatchlistViewModel.add` rejects duplicates, fetches a published release and stores the follow in the selected storage mode. The form disables repeat submission while saving. The list supports manual refresh, an unread-only filter and sorting; no background polling is used.")
page_break()

# Page 5: release reading and local account boundary.
heading("Release details and session boundary")
paragraph(
    "The detail view presents a fetched release and a read-state action. The account menu identifies Local Demo and offers an exit action. "
    "Neither screen demonstrates Firebase sign-in or Firestore persistence."
)
screenshot_pair(5, SCREENSHOTS[4:6])
heading("Remembering the release that was read", 2)
paragraph("Mark as Read saves the ID of the displayed release as `lastReadReleaseID`. A newer release has a different ID and appears unread. The read marker does not depend on comparing version strings. Leaving Local Demo keeps its on-device file separate from the signed-in user's Firestore records.")
page_break()

# Data handling and lab coverage share a page without repeating the screen notes.
heading("Data handling and lab concepts")
heading("From GitHub JSON to Swift values", 2)
paragraph("`GitHubService` requests `https://api.github.com/repos/{owner}/{repo}/releases/latest`. `GitHubRelease` decodes `id`, `tag_name`, `name`, `body`, `published_at` and `html_url`. Optional metadata has explicit fallbacks. `GitHubCodec` distinguishes not-found, request-limit and other HTTP failures; a safe release link must use HTTPS on github.com.")
paragraph("A failed refresh may leave the last successful release visible together with its error and fetched timestamp. `RefreshGate` queues an extra pass when a collection update arrives during a refresh. Session generation checks discard results belonging to an earlier account or data source.")
heading("Saving a user's watchlist", 2)
paragraph("Firestore follows are stored at `users/{uid}/watchlist/{repositoryID}`. The document ID uses `~` in place of the repository slash. Each entry holds its repository, display name, last-read release ID and creation time. Rules restrict access to the matching UID. A listener reads changes; add, rename, mark-read and delete create or update the relevant record. Sign-out removes the listener and clears account state.")
paragraph("Local Demo uses `LocalWatchStore` and a separate JSON file. Offline Samples loads bundled release snapshots and labels them as samples. Neither mode establishes Firebase cloud operation.")
heading("Where the taught concepts appear", 2)
simple_table(
    ["Lab", "Implementation to explain"],
    [
        ("1: Swift", "Models.swift: typed values, optionals, guards, switches and computed properties. Refresh work uses loops, functions and closures."),
        ("2: SwiftUI", "Model structs, observable classes and ReleaseFetching protocol; views combine Text, Image, Button, List and Form."),
        ("3: State and navigation", "AppRootView owns NavigationPath; form/filter values use @State; RepositoryInput uses @Binding; child views receive @ObservedObject."),
        ("4: Firebase", "FirebaseSetup loads options; AuthViewModel handles account actions; WatchlistViewModel performs Firestore CRUD and listens for updates."),
        ("5: JSON and observation", "URLSession, Codable and JSONDecoder fetch and parse releases. @Published updates views; @StateObject owns models and @EnvironmentObject shares auth."),
    ],
    [1.3, 5.1],
)
paragraph("The separate setup and code explanation guides in `documents/` identify each file and show small, practical changes for the viva. Individual lecture examples such as console input or force-unwrapping are not inserted into the app without a use for them.")
page_break()

# Page 8: evidence and honest limits.
heading("Verification and remaining limits")
paragraph(
    f"The Mac verification logs record {test_count} passing core tests and a successful generic iOS Simulator build. Firebase backend REST checks passed separately. "
    "The six screenshots show the app in Local Demo, with live GitHub lookups on the populated-list and release-detail screens."
)
simple_table(
    ["Area", "Recorded evidence"],
    [
        ("Core tests", f"{test_count} XCTest cases passed; {test_failures} failures. Test log identifies {build_evidence['swift_tests']['platform_in_log']}."),
        ("iOS Simulator build", f"BUILD SUCCEEDED; generic iOS Simulator destination; code signing disabled. SDK: {simulator_sdk}; recorded Xcode build: {xcode_build}."),
        ("Firebase package", f"Exact Firebase Apple SDK version {firebase_version} resolved."),
        ("Firebase backend", "Separate REST checks passed email sign-up/sign-in, own-record CRUD and read-state updates, access-denial checks and oversized-name validation."),
        ("App screenshots", "Six returned native screens; Local Demo storage; live GitHub release data visible on the populated list/detail."),
    ],
    [1.55, 4.85],
)
heading("What these results do not establish", 2)
bullets([
    "The Local Demo screenshots do not verify Firebase sign-in, native SDK Firestore CRUD or cloud persistence through the iOS app.",
    "No signed physical-iPhone build or device run is recorded. The supplied build used a generic simulator destination with code signing disabled.",
    "The build log identifies SDK 26.5 and Xcode build number 17F113; it does not state the Xcode marketing version or exact simulator device model.",
])
heading("References", 2)
for item in [
    "Apple, SwiftUI documentation: https://developer.apple.com/documentation/swiftui",
    "Apple, Encoding and decoding custom types: https://developer.apple.com/documentation/foundation/encoding-and-decoding-custom-types",
    "GitHub, REST API releases: https://docs.github.com/en/rest/releases/releases",
    "Google Firebase, Authentication for Apple platforms: https://firebase.google.com/docs/auth/ios/start",
    "Google Firebase, Cloud Firestore and security rules: https://firebase.google.com/docs/firestore",
    "CSE 3218 Mobile Computing Laboratory materials, Labs 1–5.",
    "Project source: https://github.com/FahimHossen121/release-watch",
]:
    item_p = doc.add_paragraph(item)
    item_p.paragraph_format.left_indent = Inches(0.2)
    item_p.paragraph_format.first_line_indent = Inches(-0.2)
    item_p.paragraph_format.space_after = Pt(3)
    for item_run in item_p.runs:
        item_run.font.size = Pt(10)

doc.core_properties.title = "Release Watch: GitHub Release Tracker"
doc.core_properties.author = "Md Fahim Hossen"
doc.core_properties.subject = "CSE 3218 Mobile Computing Laboratory project report"
doc.core_properties.keywords = "SwiftUI, GitHub releases, Firebase, Mobile Computing"
doc.save(OUT)
print(OUT)
