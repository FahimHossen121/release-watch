# Release Watch — Labs 1–5 coverage

Use this as a code-reading map, not a claim that every syntax example needs a feature. Verify the final source and live behavior before marking a topic demonstrated.

| Lab/source | Natural project use |
|---|---|
| **Lab 1: Swift deck, slides 4–24** | `let` for fixed settings, `var` for input/read state, typed IDs and strings, interpolation, comparison/logical operators, optional dates and notes, `guard` for valid repository input, optional binding and `??` for absent metadata. |
| **Lab 1: slides 25–58** | Conditional unread badges, exhaustive HTTP/error decisions, loops over followed repositories, functions for validation and decoding, and closures for sorting and button/listener actions. `GitHubService.Transport` returns a tuple `(Data, Int, [String: String])`, destructured as data, status and headers. Explain captured values in asynchronous work. |
| **Lab 2: SwiftUI Elements slides 2–9 and supplied code** | Declarative SwiftUI versus Storyboard; model structs versus observable classes; stored fields, computed `title`/`publishedDate`, static API settings, `View` and `ReleaseFetching` protocol conformance. Text, images, buttons, stacks, lists, modifiers and reusable components form the UI. |
| **Lab 3: state/binding/navigation references and report** | `@State` owns form/filter state. `@Binding` lets a child input edit a parent's draft. `NavigationStack` owns navigation, `NavigationLink` opens existing records and `NavigationPath` can open a newly added repository programmatically. |
| **Lab 4: Firebase guide and sample source** | Firebase configuration, email sign-up/sign-in/sign-out, per-user Firestore create/read/update/delete, snapshot listener and listener cleanup. Mark-as-read and rename exercise updates; remove exercises deletion. |
| **Lab 5: state and JSON reference links** | Live GitHub response decoding with `URLSession`, `Codable` and `JSONDecoder`; `ObservableObject`/`@Published`; `@StateObject` for model ownership, `@ObservedObject` for received models, `@EnvironmentObject` for the shared session. |

## Boundaries to explain honestly

Console `readLine()`, bitwise operators, forced/implicit unwrapping, `while`/`repeat-while`, `fallthrough`, variadics and functions returning closures are Lab 1 teaching examples. Lazy stored properties are taught in Lab 2 but are **not currently integrated**; `publishedDate` is computed and creates an ISO date formatter when accessed. Know small examples for the viva; do not add unsafe or unnecessary code to manufacture coverage. Safe optional handling is preferable for API data.

Storage, Analytics and Crashlytics are mentioned in the Firebase guide; the supplied lab implementation centers on Authentication and Firestore. The project notice identifies lifecycle modifiers and delegate pattern as optional additions. Confirm any teacher-specific requirement beyond this source map. The earlier Drive inspection found materials through Lab 5, not a separate Lab 6 handout.

The app's GitHub integration reads public information. Firebase stores the student's watchlist and last-read release IDs. Backend REST checks in `cloud-smoke-results.json` passed Auth, CRUD and access isolation. The returned Mac simulator build succeeded. Native Firebase SDK interaction still needs verification: the returned screenshots use Local Demo. Sample-mode success does not establish those checks.
