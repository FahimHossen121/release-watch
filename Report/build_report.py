from pathlib import Path
import json
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
OUT = BASE / "ReleaseWatch_Project_Report_2207007_DRAFT.docx"
SHOTS = BASE / "screenshots"
SHOTS.mkdir(exist_ok=True)
CONFIG = BASE / "evidence.json"
evidence = json.loads(CONFIG.read_text()) if CONFIG.exists() else {}
figures = [
    ("01-sign-in.png", "Sign-in and registration interface", "The configured app presents email/password authentication and a separate Local Demo entry."),
    ("02-empty-watchlist.png", "Empty watchlist in Local Demo", "Local Demo saves on the device. Offline Samples is switched off."),
    ("03-add-repository.png", "Add Repository form", "The form accepts a public repository and an optional display name."),
    ("04-watchlist.png", "Watchlist with live GitHub releases", "The Local Demo list contains Rectangle and SwiftLint, with fetched versions and timestamps."),
    ("05-release-detail.png", "SwiftLint release details", "The detail screen displays the fetched version, publication date, unread state and release notes."),
    ("06-account-menu.png", "Local Demo account menu", "The account menu identifies local storage and offers Leave Local Demo."),
]
# A completed document can record a remaining test limitation honestly. Never
# infer native Firebase verification merely from Local Demo screenshots.
complete = evidence.get("xcode_build_verified", False) and all((SHOTS / f[0]).exists() for f in figures)
if complete:
    OUT = BASE / "ReleaseWatch_Project_Report_2207007.docx"

def font(size=11, bold=False):
    return ImageFont.truetype("C:/Windows/Fonts/calibrib.ttf" if bold else "C:/Windows/Fonts/calibri.ttf", size)

def diagram():
    im = Image.new("RGB", (1400,430), "white"); d=ImageDraw.Draw(im)
    boxes=[(90,15,1310,95,"SwiftUI views: Sign In, Watchlist, Add/Edit, Release Details"),
           (90,150,1310,230,"Observable models: AuthViewModel and WatchlistViewModel"),
           (90,285,1310,365,"Services: GitHub API, Firestore and local demo storage")]
    for x1,y1,x2,y2,t in boxes:
        d.rounded_rectangle((x1,y1,x2,y2),radius=13,fill="#f5f5f5",outline="#777777",width=2)
        d.text(((x1+x2)/2,(y1+y2)/2),t,font=font(30),fill="#171717",anchor="mm")
    for y1,y2 in [(95,150),(230,285)]:
        d.line((700,y1,700,y2-12),fill="#777777",width=3);d.polygon([(691,y2-20),(709,y2-20),(700,y2-8)],fill="#777777")
    d.text((700,405),"GitHub public JSON  |  Firebase Auth / Firestore  |  Explicit local demo",font=font(27),fill="#171717",anchor="mm")
    f=BASE/'architecture.png'; im.save(f);return f

doc=Document(); sec=doc.sections[0];sec.page_width=Inches(8.5);sec.page_height=Inches(11)
sec.top_margin=sec.bottom_margin=sec.left_margin=sec.right_margin=Inches(1)
for name in ['Normal','Title','Heading 1','Heading 2','Heading 3','Caption','Table Grid','List Bullet','List Number']:
    st=doc.styles[name];st.font.name='Calibri';st.font.color.rgb=RGBColor(0,0,0)
    st._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'Calibri')
normal=doc.styles['Normal'];normal.font.size=Pt(11);normal.paragraph_format.line_spacing=1.06;normal.paragraph_format.space_after=Pt(6)
for name,size in [('Heading 1',13),('Heading 2',12),('Heading 3',11)]:
    s=doc.styles[name];s.font.size=Pt(size);s.font.bold=True;s.paragraph_format.space_before=Pt(8);s.paragraph_format.space_after=Pt(5)
    s.paragraph_format.keep_with_next=True
sec.different_first_page_header_footer=True
pg=OxmlElement('w:pgNumType');pg.set(qn('w:start'),'0');sec._sectPr.append(pg)
footer=sec.footer.paragraphs[0];footer.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=footer.add_run();fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');r._r.addnext(fld)
header=sec.header.paragraphs[0];header.text='Release Watch - report draft pending runtime evidence' if not complete else 'Release Watch';header.style='Caption'
header.runs[0].font.size=Pt(8);header.runs[0].font.color.rgb=RGBColor(90,90,90)

def p(t='',bold=False):
    x=doc.add_paragraph();x.add_run(t).bold=bold;return x

def h(t,level=1):doc.add_heading(t,level)
def bullets(items):
    for t in items:doc.add_paragraph(t,'List Bullet')
def table(headers,rows,widths=None):
    t=doc.add_table(rows=1,cols=len(headers));t.style='Table Grid';t.autofit=False
    for i,s in enumerate(headers):t.rows[0].cells[i].text=s
    for c in t.rows[0].cells:
        tcPr=c._tc.get_or_add_tcPr();sh=OxmlElement('w:shd');sh.set(qn('w:fill'),'F2F2F2');tcPr.append(sh)
    for row in rows:
        cells=t.add_row().cells
        for i,s in enumerate(row):cells[i].text=str(s)
    for row in t.rows:
        for i,c in enumerate(row.cells):
            if widths:c.width=Inches(widths[i])
            for pp in c.paragraphs:
                pp.paragraph_format.space_after=Pt(4);pp.paragraph_format.space_before=Pt(3)
                for rr in pp.runs:rr.font.size=Pt(10)
        pr=row._tr.get_or_add_trPr();el=OxmlElement('w:cantSplit');pr.append(el)
    return t

def page():doc.add_page_break()

def figure(n,rec):
    name,title,note=rec;f=SHOTS/name
    if f.exists():
        im=Image.open(f);w,hh=im.size;maxw=5.8;maxh=3.65
        width=min(maxw,maxh*w/hh)
        para=doc.add_paragraph();para.alignment=WD_ALIGN_PARAGRAPH.CENTER
        para.add_run().add_picture(str(f),width=Inches(width))
    else:
        t=doc.add_table(rows=1,cols=1);t.style='Table Grid';t.rows[0].height=Inches(2.65)
        cell=t.cell(0,0);pp=cell.paragraphs[0];pp.alignment=WD_ALIGN_PARAGRAPH.CENTER
        pp.add_run('RUNTIME SCREENSHOT PENDING').bold=True
        pp=cell.add_paragraph(note);pp.alignment=WD_ALIGN_PARAGRAPH.CENTER
        cell.vertical_alignment=1
    para=doc.add_paragraph(f'Figure {n}: {title}','Caption');para.alignment=WD_ALIGN_PARAGRAPH.CENTER
    para.paragraph_format.space_after=Pt(12)

def figure_pair(first_number, records):
    t = doc.add_table(rows=2, cols=2)
    t.autofit = False
    for col, rec in enumerate(records):
        name, title, note = rec
        cell = t.cell(0, col)
        cell.width = Inches(3.25)
        pp = cell.paragraphs[0]
        pp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pp.paragraph_format.space_after = Pt(3)
        im = Image.open(SHOTS / name)
        width = min(2.75, 6.1 * im.width / im.height)
        pp.add_run().add_picture(str(SHOTS / name), width=Inches(width))
        pp = t.cell(1, col).paragraphs[0]
        pp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pp.paragraph_format.space_after = Pt(5)
        rr = pp.add_run(f'Figure {first_number + col}: {title}')
        rr.italic = True
        rr.font.size = Pt(9)
    for row in t.rows:
        pr = row._tr.get_or_add_trPr()
        pr.append(OxmlElement('w:cantSplit'))

# Cover: match the provided reference's simple university/table hierarchy.
p('Khulna University of Engineering & Technology (KUET)',True)
p('Department of Computer Science and Engineering',True)
p('Course: Mobile Computing Laboratory',True);p('Course No: CSE 3218',True)
p();x=p('Project Report');x.runs[0].font.size=Pt(24)
p('Release Watch - GitHub Release Tracker',True)
p('Submitted by',True)
table(['Name','Roll','Group'],[['Md Fahim Hossen','2207007','A1']],[3.5,1.4,1.6])
p('Submitted to',True)
table(['Name','Designation','Department'],[['Mr. Md. Repon Islam','Assistant Professor','Department of CSE, KUET'],['Ms. Most. Kaniz Fatema Isha','Lecturer','Department of CSE, KUET']],[2.65,1.5,2.35])
p();p('Project showcase date: 02 December 2026')
if not complete:
    p('DRAFT - runtime screenshots and Xcode/Firebase verification pending.',True)
    p('The source project and report are being prepared. This version must be updated with genuine screenshots and recorded test results before printing for final submission.')
page()

h('1. Introduction');h('1.1 Background',2)
p('Software tools publish release notes on separate GitHub repository pages. A user following several tools has to revisit those pages to find out what changed and remember which release notes have already been read.')
h('1.2 Problem statement',2)
p('A small personal watchlist is needed to bring the latest published releases together and keep the user\'s read status in one place. Public release information should come from GitHub, while personal follow and read records should belong to the signed-in user.')
h('1.3 Objectives',2)
for s in ['Create a SwiftUI app with email/password registration, sign-in and sign-out.','Add public repositories to a personal watchlist, rename their display labels and remove them.','Fetch the latest published stable release and decode its version, date, notes and link from live GitHub JSON.','Open release details, mark the displayed release as read or unread, and filter unread entries.','Store each user\'s watchlist and last-read release ID in Cloud Firestore.','Demonstrate state, bindings, observable objects, stack navigation and JSON decoding from Labs 1-5.']:
    doc.add_paragraph(s,'List Number')
h('1.4 Scope',2)
p('Release Watch is a personal information app for public GitHub repositories. It targets iPhone on iOS 16 with a conventional Xcode 14 project. It follows the latest published stable release only. It does not download updates, install software, modify a GitHub repository, or provide push notifications. Local demo storage and offline samples are clearly identified as separate modes.')
h('2. Requirements');h('2.1 Functional requirements',2)
table(['ID','Requirement'],[['FR-1','Register, sign in and sign out with email/password Firebase Authentication.'],['FR-2','Add a valid public owner/repository or supported GitHub URL and prevent duplicate follows.'],['FR-3','List followed repositories and fetch their latest stable release on manual refresh.'],['FR-4','Read release notes and open the official GitHub release link.'],['FR-5','Mark a displayed release read/unread, filter unread items and sort the list.'],['FR-6','Rename or delete a follow; save the watchlist and read state for each user.'],['FR-7','Show loading, empty, invalid-input, no-release, network and request-limit states honestly.']],[0.6,5.9])
page()

h('2.2 Non-functional requirements',2)
bullets(['Privacy: access to each Firestore watchlist is restricted to the matching signed-in UID.','Compatibility: iOS 16 and Swift 5.7-compatible app code; Firebase Apple SDK fixed at 10.9.0 following the provided lab-tested project settings.','Usability: native controls, clear unread labels and source/fetch indicators; no fake release data on a failed request.','Maintainability: models, observable state, network access, storage and views have separate responsibilities.'])
h('2.3 Tools and technologies',2)
table(['Category','Tool / technology'],[['Language and interface','Swift, SwiftUI'],['Target / built SDK','iOS 16 minimum; simulator SDK 26.5; Firebase 10.9.0'],['Public data','GitHub REST API - latest public release'],['Data parsing','URLSession, Codable, JSONDecoder'],['Authentication and database','Firebase Authentication and Cloud Firestore']],[1.7,4.8])
h('3. System Design');h('3.1 Architecture',2)
p('The app separates the user interface, observable models and service responsibilities. Views display published state and send actions to view models. GitHubService fetches releases, while the storage layer handles Firestore or the explicitly selected local demo store.')
doc.add_picture(str(diagram()),width=Inches(6.5),height=Inches(2.0));p('Release Watch architecture: views, observable state and external data services.')
h('3.2 Firestore structure',2)
p('Follows live under users/{uid}/watchlist/{repositoryID}. A canonical owner~repository ID avoids slash-separated paths. Each record stores the repository, display name, last-read release ID and creation time. Rules restrict access to the matching signed-in UID.')
page()

h('3.3 Navigation structure',2)
p('A signed-out user sees the authentication screen. A signed-in user enters a NavigationStack containing the watchlist. NavigationLink opens an existing entry by its stable ID. After a successful add, NavigationPath can open the new release detail in code. Add and rename forms use a sheet. Detail screens resolve the current entry by ID, avoiding stale copied data.')
h('3.4 State management',2)
table(['Concept','Use in Release Watch'],[['@StateObject','The app or root view creates and owns observable models.'],['@EnvironmentObject','The shared authentication session is available to child screens.'],['ObservableObject / @Published','Changes to the watchlist, results, loading and error state refresh the UI.'],['@State','Form input, filters, sorting, sheet visibility and NavigationPath.'],['@Binding','Reusable form controls edit values owned by their parent.'],['@ObservedObject','A child view observes a model supplied by its parent.']],[2.3,4.2])
h('4. Implementation');h('4.1 App launch and authentication',2)
p('The student\'s own Firebase project, release-watch-2bc80, is configured on the Spark plan with Email/Password Authentication and a Standard Firestore database in nam5. The app bundles its own GoogleService-Info.plist. Firebase is initialized only when that configuration is present and valid. Authentication uses Firebase email/password accounts. Missing configuration is explained on screen instead of being disguised as a successful login. Local Demo is a separate entry path and is not evidence of an active Firebase connection.')
h('4.2 Repository validation and latest-release lookup',2)
p('RepositoryID normalizes a supported GitHub URL or owner/repository string and rejects invalid or unrelated paths. GitHubService builds a request against the fixed api.github.com host and the /repos/{owner}/{repo}/releases/latest endpoint. It decodes a successful response with Codable and maps HTTP errors into readable messages. A 404 may mean no published stable release as well as a missing or private repository.')
h('4.3 JSON parsing and release details',2)
p('The response model maps id, tag_name, name, body, published_at and html_url into Swift properties. The detail page shows the version, available publication date and notes. A missing title falls back to the tag; absent notes or dates are stated explicitly. Only a safe HTTPS GitHub link is offered for opening the original release.')
page()

h('4.4 Read state and list behavior',2)
p('An entry is unread when a successfully fetched latest release ID differs from its lastReadReleaseID. Mark as Read records the ID of the release currently displayed. A later release has a different ID and therefore becomes unread. Version text is not compared, because tag names do not all follow one numerical format. A missing result is unknown rather than an unread release.')
p('The watchlist supports manual refresh, an unread-only filter and sorting. A timestamp identifies cached results. Cached results may remain visible when refresh fails, but the failure must remain visible too. There is no background polling.')
h('4.5 Firestore CRUD and account changes',2)
p('Adding a follow creates a watchlist document. The collection listener reads account-scoped follows. Renaming a display label or changing the last-read release ID updates the document, and removing the follow deletes it. The listener is detached and in-memory account state is cleared on sign-out. Results from an earlier session must not enter a later account\'s view.')
h('4.6 Local demo and sample data',2)
p('The local store persists demo follows in a separate JSON file. Cloud failures do not silently save to this file. Offline Samples is an explicit option that reads bundled real GitHub responses; sample results are labeled. A repository without a bundled response shows that limitation instead of receiving fabricated release notes.')
h('4.7 Swift concepts from Labs 1-5',2)
table(['Source topic','Concrete example'],[['Swift basics','Repository strings, release IDs, optional fields, guards, switches, loops, sorting closures and functions.'],['Classes, structs and protocols','Release and watch entries are structs; observable models are classes; the fetching protocol separates the client from its implementation.'],['Properties','Stored identity, computed titles/dates and read state, and static validation/settings values.'],['SwiftUI and navigation','Text, images, buttons, stacks, lists, form bindings, NavigationStack, NavigationLink and NavigationPath.'],['Firebase and observable JSON state','Email/password Auth, account-scoped Firestore CRUD, snapshot listener, Codable and published loading/result/error values.']],[2.05,4.45])
p('Console input, force unwrapping, bitwise operations and every alternative loop form are not forced into the app merely to reproduce individual slide examples. They remain language topics the student should be able to explain. The Firebase guide mentions additional services, but the supplied sample centers on Auth and Firestore.')
page()

h('4.8 Application screenshots',2)
p('These six native app screenshots were returned with the successful Mac build. The watchlist and account screens explicitly use Local Demo, with live GitHub requests enabled. They demonstrate the interface and release lookup; they do not establish native Firebase sign-in or Firestore persistence.')
figure_pair(1,figures[:2]);page()
figure_pair(3,figures[2:4]);page()
figure_pair(5,figures[4:6]);page()

h('5. Results and Discussion')
if complete:
    p(evidence.get('results_summary','The final runtime results are recorded in the accompanying evidence file.'))
else:
    p('Eleven portable core tests passed on Linux using Swift 6 in Swift 5 language mode. Eleven Swift source files also passed syntax parsing. Separate REST tests against the student\'s real Firebase backend passed sign-up/sign-in, Firestore CRUD, rename, read-state persistence and security checks. These results do not establish an Xcode build or native iOS runtime: those checks and genuine screenshots remain outstanding.')
table(['Check','Evidence status'],[['Core logic on Khalid\'s Mac','11 XCTest cases passed with zero failures in the returned log.'],['Xcode simulator build','BUILD SUCCEEDED in the returned xcodebuild log; Firebase resolved at 10.9.0.'],['Firebase backend REST tests','Passed email sign-up/sign-in, create/read/rename/read-state/delete and test-data cleanup.'],['Firestore security REST tests','Denied unsigned and other-account access; rejected an 81-character display name.'],['Native UI and live GitHub','Six returned screenshots show the app, Local Demo watchlist and fetched release details.'],['Native Firebase SDK runtime','Not established by the returned screenshots; they show Local Demo, which does not use Firebase.'],['Physical iPhone / signed build','Not tested by the supplied simulator build log.']],[2.5,4.0])
h('6. Limitations')
bullets(['Public repositories with published releases are supported; private repositories, draft releases and prereleases are outside the first-version scope.','GitHub limits unauthenticated requests by originating IP; a shared lab network can consume the same quota. Refresh is manual to keep requests modest.','No software installation, background polling, automatic push notification or full release-history browser is included.','The returned screenshots demonstrate Local Demo with live release lookup. Native email authentication and account-scoped Firestore persistence still require an app-level check; the separate backend REST checks passed.','Only a simulator build is evidenced. A signed physical-device build and its framework signing behavior have not been tested.'])
h('7. Conclusion')
p('Release Watch applies SwiftUI state management, navigation and JSON decoding to a practical release-tracking interface. The returned Mac build succeeded, all eleven core tests passed, and the app screenshots show live release information in Local Demo. Firebase Authentication and Firestore are implemented and the backend checks passed; their native app workflow remains a separate verification step.')
page()

h('References')
refs=[
'Apple Inc. SwiftUI documentation. https://developer.apple.com/documentation/swiftui',
'Apple Inc. Encoding and decoding custom types. https://developer.apple.com/documentation/foundation/encoding-and-decoding-custom-types',
'GitHub. REST API endpoints for releases. https://docs.github.com/en/rest/releases/releases',
'GitHub. Rate limits for the REST API. https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api',
'Google. Firebase Authentication for Apple platforms. https://firebase.google.com/docs/auth/ios/start',
'Google. Cloud Firestore documentation and security rules. https://firebase.google.com/docs/firestore',
'Google. Firebase Apple SDK release notes. https://firebase.google.com/support/release-notes/ios',
'CSE 3218 teacher materials: Introduction to Swift (Lab 1); Introduction to SwiftUI Elements and supplied code (Lab 2); state, binding and navigation references (Lab 3); Firebase guide and sample code (Lab 4); observable state and JSON references (Lab 5).',
]
for i,t in enumerate(refs,1):p(f'{i}. {t}')
h('Appendix: Source Code and Verification')
p('Source repository: https://github.com/FahimHossen121/release-watch. The accompanying project contains the Xcode project, Swift source, Firebase rules, sample JSON and setup/coverage/viva guides. The Firebase client plist is provided privately and excluded from Git.')
p('Small changes to practise before the viva: reverse the list sort, add a display-name length check, or add a Mark as Unread button. Explain the relevant state owner, binding and write before changing the code.')
p('Core tests and a simulator build can be rerun with bash scripts/check-on-mac.command from the project root. The supplied build log ends with BUILD SUCCEEDED. The six screenshot files are preserved unchanged from Khalid\'s returned ZIP. Read docs/VALIDATION.md for the remaining native cloud verification step.')
if not complete:
    h('Completion items before printing',2)
    bullets(['Run Release Watch on the lab Mac or an available iPhone simulator/device.','Run the configured Firebase sign-in, CRUD, persistence and two-account checks through the iOS app; the backend REST checks already passed.','Place the six genuine evidence screenshots in Report/screenshots using the names listed in screenshots/README.md.','Record verification in Report/evidence.json and rebuild this report. Confirm every page and caption before printing.'])

doc.core_properties.title='Release Watch - GitHub Release Tracker'
doc.core_properties.author='Md Fahim Hossen'
doc.core_properties.subject='CSE 3218 project report'
doc.save(OUT)
(SHOTS/'README.md').write_text('# Captured runtime screenshots\n\n'+ '\n'.join(f'- `{f}`: {t}. {n}' for f,t,n in figures)+'\n\nThese six images are unchanged from Khalid\'s returned ZIP. The watchlist/account screens show Local Demo; they do not prove Firebase cloud operation. For an additional native cloud check, run scripts/capture-report-screenshots.command after signing in with a real Firebase account. It saves separate 07-10 evidence files without replacing the returned images. Do not mark native Firebase as verified without completing the app-level checks.\n',encoding='utf8')
print(OUT)
