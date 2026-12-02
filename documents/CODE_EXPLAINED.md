# Release Watch: code explained

A beginner-friendly guide to the current project source. Read the examples beside the linked files: snippets focus on small parts of the current app and may be reformatted or omit nearby lines. Open the linked file before editing. Proposed changes are labelled separately and have not been applied to the app. The order follows what happens when the app launches, then traces one repository through GitHub, local storage or Firestore.

## Contents

1. [Start here](#start-here)
2. [SwiftUI and Swift basics used throughout](#swiftui-and-swift-basics-used-throughout)
3. [Launch, Firebase setup and sign-in](#launch-firebase-setup-and-sign-in)
4. [Root navigation and sign-in screen](#root-navigation-and-sign-in-screen)
5. [Watchlist screen and its actions](#watchlist-screen-and-its-actions)
6. [Add, rename and release detail screens](#add-rename-and-release-detail-screens)
7. [Models, validation and GitHub requests](#models-validation-and-github-requests)
8. [Local and cloud watchlist behavior](#local-and-cloud-watchlist-behavior)
9. [Rules, resources and project files](#rules-resources-and-project-files)
10. [Tests and scripts](#tests-and-scripts)
11. [Safe, typical changes](#safe-typical-changes)
12. [Connection to Labs 1–5](#connection-to-labs-15)
13. [Viva questions to practise](#viva-questions-to-practise)
14. [What has and has not been verified](#what-has-and-has-not-been-verified)

## Start here

Release Watch follows public GitHub repositories, fetches each repository’s latest published stable release, and lets the user mark that release read. In Firebase mode, the watchlist is stored under the signed-in user. **Local Demo** stores a separate list on this device. **Offline Samples** is an optional source of bundled snapshots inside Local Demo.

### Suggested reading order

1. [`ReleaseWatch/ReleaseWatchApp.swift`](../ReleaseWatch/ReleaseWatchApp.swift) — app entry point and shared authentication model.
2. [`ReleaseWatch/Services/FirebaseSetup.swift`](../ReleaseWatch/Services/FirebaseSetup.swift) — optional Firebase startup.
3. [`ReleaseWatch/Services/AuthViewModel.swift`](../ReleaseWatch/Services/AuthViewModel.swift) — Firebase session and Local Demo state.
4. [`ReleaseWatch/Views/AppRootView.swift`](../ReleaseWatch/Views/AppRootView.swift) — chooses sign-in or watchlist; also contains `SignInView` and `NoticeView`.
5. [`ReleaseWatch/Views/WatchlistView.swift`](../ReleaseWatch/Views/WatchlistView.swift) — filtering, sorting, list rows and user actions.
6. [`ReleaseWatch/Views/RepositoryFormView.swift`](../ReleaseWatch/Views/RepositoryFormView.swift) — add/rename form and bound text input.
7. [`ReleaseWatch/Views/ReleaseDetailView.swift`](../ReleaseWatch/Views/ReleaseDetailView.swift) — release notes and read-state action.
8. [`ReleaseWatch/Core/Models.swift`](../ReleaseWatch/Core/Models.swift) — repository identity, API models, errors and refresh gate.
9. [`ReleaseWatch/Core/GitHubService.swift`](../ReleaseWatch/Core/GitHubService.swift) — HTTP request and injected transport.
10. [`ReleaseWatch/Core/LocalWatchStore.swift`](../ReleaseWatch/Core/LocalWatchStore.swift) and [`ReleaseWatch/Services/WatchlistViewModel.swift`](../ReleaseWatch/Services/WatchlistViewModel.swift) — local/cloud persistence and refresh flow.

### File map

| Area | Files | Responsibility |
|---|---|---|
| App | [`ReleaseWatchApp.swift`](../ReleaseWatch/ReleaseWatchApp.swift) | Starts Firebase when possible, owns `AuthViewModel`, injects it into SwiftUI. |
| Views | [`AppRootView.swift`](../ReleaseWatch/Views/AppRootView.swift), [`WatchlistView.swift`](../ReleaseWatch/Views/WatchlistView.swift), [`RepositoryFormView.swift`](../ReleaseWatch/Views/RepositoryFormView.swift), [`ReleaseDetailView.swift`](../ReleaseWatch/Views/ReleaseDetailView.swift) | Sign-in, navigation, watchlist, forms, release details and reusable rows/notice. |
| Services | [`AuthViewModel.swift`](../ReleaseWatch/Services/AuthViewModel.swift), [`FirebaseSetup.swift`](../ReleaseWatch/Services/FirebaseSetup.swift), [`WatchlistViewModel.swift`](../ReleaseWatch/Services/WatchlistViewModel.swift) | Authentication state, Firebase startup, cloud/local watchlist operations. |
| Core | [`Models.swift`](../ReleaseWatch/Core/Models.swift), [`GitHubService.swift`](../ReleaseWatch/Core/GitHubService.swift), [`LocalWatchStore.swift`](../ReleaseWatch/Core/LocalWatchStore.swift) | Validation, Codable models, HTTP decoding, local JSON persistence. |
| Tests | [`CoreTests.swift`](../Tests/CoreTests.swift), [`ServiceTests.swift`](../Tests/ServiceTests.swift) | Portable model/storage/HTTP behavior tests; they do not build the SwiftUI app. |
| Backend and project | [`firestore.rules`](../Firebase/firestore.rules), [`Package.swift`](../Package.swift), [`project.pbxproj`](../ReleaseWatch.xcodeproj/project.pbxproj) | Firestore access rules, Swift package test target and Xcode app target. |
| Resources and scripts | [`sample-releases.json`](../ReleaseWatch/Resources/sample-releases.json), [`generate_project.py`](../scripts/generate_project.py), [`check-on-mac.command`](../scripts/check-on-mac.command), [`capture-report-screenshots.command`](../scripts/capture-report-screenshots.command), [`package_for_khalid.py`](../scripts/package_for_khalid.py) | Offline samples/assets, deterministic Xcode project generation, Mac build checks, optional screenshots and private ZIP packaging. |

There are 11 Swift files in the iOS app target. The portable Swift package uses the three `ReleaseWatch/Core` files and the two test files; it does not compile SwiftUI views, Firebase services or the iOS target.

## SwiftUI and Swift basics used throughout

### Who owns changing data?

- `@State` owns a small value local to one view, such as text typed into a form or whether a sheet is open.
- `@StateObject` creates and owns an observable model for the lifetime of a view identity.
- `@ObservedObject` receives a model owned elsewhere and redraws when its published values change.
- `@EnvironmentObject` reads a shared object that an ancestor injected with `.environmentObject(...)`.
- `@Published` marks a model property whose changes should notify SwiftUI.
- `@Binding` passes a read/write connection to a value owned by the parent. The `$` form, such as `$repository`, creates that connection.

Do not create a second source of truth for an input that already belongs to a parent. `RepositoryInput` receives a binding so the form owns the text and the smaller input view edits it directly.

### Main actor, `Task`, `async` and `await`

The two view models are marked `@MainActor`. Their UI-facing published state is read and updated on the main actor. SwiftUI button closures are synchronous, so a button starts `Task { await ... }` when it needs to call an asynchronous method. Inside that method, `await` marks a point where the network or Firebase operation can suspend while other work continues.

### `guard`, `defer`, `do/catch` and `throws`

- `guard` checks a required condition and exits early when it is false. This keeps the main path less nested.
- A method marked `throws` can report an error to its caller. `try` marks a call that may throw.
- `do/catch` handles a thrown error and turns it into UI state or a user-facing message.
- `defer` runs its cleanup code when the current scope exits, including after a thrown error. Here it resets busy/refresh state.
- `try?` intentionally converts an error to `nil`; use it only where ignoring that error is acceptable. For example, the form uses `try? RepositoryID(...)` to make a live validity check, while saving uses throwing methods so the user can see the reason for failure.

## Launch, Firebase setup and sign-in

### [`ReleaseWatch/ReleaseWatchApp.swift`](../ReleaseWatch/ReleaseWatchApp.swift)

`@main` marks the one Swift type where the application starts. `@StateObject` keeps the authentication model alive. The order in `init()` matters: Firebase is configured before `AuthViewModel` checks `Auth.auth()`.

```swift
init() {
    FirebaseSetup.configure()
    _auth = StateObject(wrappedValue: AuthViewModel())
}
```

The `WindowGroup` creates the first app window. `.environmentObject(auth)` makes the same authentication model available to `AppRootView` and its descendants; `.tint(.indigo)` sets a shared accent color. If adding another shared model, decide which view owns it and inject it once at the appropriate level.

### [`ReleaseWatch/Services/FirebaseSetup.swift`](../ReleaseWatch/Services/FirebaseSetup.swift)

`configured` is private for writing, but readable by the rest of the app. `configure()` first avoids configuring twice, then looks for `GoogleService-Info.plist` inside the built app. If the file is absent or unreadable, it returns and Local Demo remains available. If its bundle ID does not match this app, it sets an explanatory message and does not configure Firebase. Only after those checks does it call `FirebaseApp.configure(options:)`.

```swift
guard let path = Bundle.main.path(forResource: "GoogleService-Info", ofType: "plist"),
      let options = FirebaseOptions(contentsOfFile: path) else { return }
guard options.bundleID == Bundle.main.bundleIdentifier else {
    message = "Firebase bundle ID does not match this app. Register com.student.ReleaseWatch and replace GoogleService-Info.plist."
    return
}
FirebaseApp.configure(options: options)
configured = true
```

This plist is Firebase **client configuration**, not an administrator credential. Its contents are deliberately not reproduced here. The Xcode project copies it only if it exists at `ReleaseWatch/GoogleService-Info.plist`; do not add a second copy to Copy Bundle Resources.

### [`ReleaseWatch/Services/AuthViewModel.swift`](../ReleaseWatch/Services/AuthViewModel.swift)

`sessionID` is either a Firebase UID, the Local Demo marker `local-demo`, or `nil` when signed out. `email`, `errorMessage` and `isBusy` supply the sign-in screen. `configured` forwards the setup state; `isDemo` derives the mode from the sentinel instead of storing a second Boolean.

On initialization, an already authenticated Firebase user restores the UID/email, then an auth-state listener keeps the model synchronized. The callback uses `Task { @MainActor in ... }` before changing published state. It ignores Firebase's sign-out event while Local Demo is active; leaving Local Demo is handled by `signOut()` itself.

`authenticate(email:password:register:)` trims surrounding whitespace from email, rejects a missing `@` or empty password, and requires at least six characters for account creation. It sets `isBusy`, chooses Firebase create-user or sign-in, copies the returned UID/email, displays Firebase errors, and clears the busy flag with `defer`. Firebase performs the authoritative credential validation; the local checks are only quick form checks.

```swift
do {
    let result: AuthDataResult
    if register {
        result = try await Auth.auth().createUser(withEmail: cleanEmail, password: password)
    } else {
        result = try await Auth.auth().signIn(withEmail: cleanEmail, password: password)
    }
    sessionID = result.user.uid
} catch {
    errorMessage = error.localizedDescription
}
```

`enterDemo()` sets the local sentinel without calling Firebase. `signOut()` calls Firebase only for a configured non-demo session; either path clears the local session/email on success. To change password rules or error presentation, update the method and sign-in UI together, then test both create and sign-in paths. Never put a real password in source, screenshots or this guide.

## Root navigation and sign-in screen

### [`ReleaseWatch/Views/AppRootView.swift`](../ReleaseWatch/Views/AppRootView.swift)

`AppRootView` receives authentication with `@EnvironmentObject`, creates the shared `WatchlistViewModel` with `@StateObject`, and owns a `NavigationPath`. If there is no session ID it displays `SignInView`. Otherwise it creates a `NavigationStack`, passes the model to `WatchlistView`, and registers a destination for a `String` repository ID.

```swift
NavigationStack(path: $path) {
    WatchlistView(model: watchlist) { id in
        path.append(id)
    }
    .navigationDestination(for: String.self) { id in
        ReleaseDetailView(model: watchlist, entryID: id)
    }
}
```

The callback means “after adding this repository, navigate to its detail ID.” `.task` connects the initial session; `.onChange(of: auth.sessionID)` repeats that connection when sign-in, sign-out or Local Demo changes the ID. `connectSession()` clears old navigation before calling the watchlist model. That prevents an open detail from one user/session remaining visible after a session change.

`SignInView` is in the same file. Its `@State` values own email text, password text and whether the user is in registration mode. The email `TextField` sets email keyboard/content hints and disables capitalization/autocorrection. `SecureField` hides password text and changes the autofill hint between new and existing passwords. The main button starts an async authentication task and changes its label/spinner while busy. It is disabled if Firebase is unavailable or an auth request is underway. The switch button toggles registration/sign-in and clears the prior error. The Local Demo button calls `enterDemo()` and does not create a Firebase account.

`NoticeView` is a reusable `Label`. It accepts text, a system image name, and a warning flag; warning notices are orange. Adding another notice style is usually best done through these inputs rather than copying the whole view.

### Property wrapper ownership at a glance

| Value | Owner | Reason |
|---|---|---|
| `auth` | App entry point (`@StateObject`) | One authentication session is shared through the view tree. |
| `watchlist` | `AppRootView` (`@StateObject`) | One watchlist model serves the list, form and detail screens. |
| `path` | `AppRootView` (`@State`) | The root controls navigation and resets it on session changes. |
| `email`, `password`, `registering` | `SignInView` (`@State`) | Temporary screen input, not saved watchlist data. |
| form repository/name | `RepositoryFormView` (`@State`) | Draft edits remain local until Save succeeds. |
| child model | Child screens (`@ObservedObject`) | Child screens observe but do not recreate the shared model. |

## Watchlist screen and its actions

### [`ReleaseWatch/Views/WatchlistView.swift`](../ReleaseWatch/Views/WatchlistView.swift)

This view owns the filter/sort selection, sheet presentation state and selected entry for rename/delete. It observes the shared model and gets the auth model from the environment.

`visibleEntries` first applies the unread filter. An entry with no successfully loaded release is not counted as unread because `WatchEntry.isUnread(latestID:)` returns false for a missing latest ID. It then sorts by release publication date when “Latest release” is selected; missing dates sort as `.distantPast`. Otherwise it sorts by the displayed title case-insensitively.

```swift
let filtered = model.entries.filter { entry in
    !unreadOnly || entry.isUnread(latestID: model.releases[entry.id]?.release.id)
}
return filtered.sorted { left, right in
    if newestFirst {
        let leftDate = model.releases[left.id]?.release.publishedDate ?? .distantPast
        let rightDate = model.releases[right.id]?.release.publishedDate ?? .distantPast
        if leftDate != rightDate { return leftDate > rightDate }
    }
    return left.title.localizedCaseInsensitiveCompare(right.title) == .orderedAscending
}
```

The Local Demo section is shown only when `model.localMode` is true. Its Offline Samples toggle constructs a `Binding` with `get` and `set`: the UI reads `model.useSamples`, and a changed value starts `changeSampleMode`. In Local Demo with samples off, the explanatory label says it is making live GitHub requests and not using Firebase.

The `List` also handles loading, empty, and filtered-empty states; model errors; and auth errors. Rows are `NavigationLink`s carrying stable entry IDs. Swipe/context actions set an editing or deleting selection. The Add and Edit sheets both call `RepositoryFormView`; successful add closes the sheet and invokes `openAdded(id)` so the root can navigate to details. The remove `confirmationDialog` uses `presenting: deleting`; its closure operates on the captured entry, so it does not depend on an optional selection that may change after the dialog opens. Delete errors are placed into the model's visible `errorMessage`.

The toolbar disables refresh/add while an incompatible operation is active. `.refreshable` provides the pull-to-refresh action. `emptyWatchlist` contains a second “up to 10” message, which matters if the watchlist capacity is changed.

`RepositoryRow` is a small view-only component. It shows the display name and canonical repository, release tag/fetch time if available, a failure or waiting label otherwise, and an unread dot when appropriate. It does not fetch data itself.

### How the controls connect to model actions

| UI action | Model method | Effect |
|---|---|---|
| Pull down or refresh button | `refresh()` | Rechecks releases; manual calls use the default forced pass. |
| Add and Save | `add(repository:displayName:)` | Checks repository/release, then persists and opens details. |
| Rename and Save | `rename(id:displayName:)` | Updates only the display name for the existing entry. |
| Remove and confirm | `remove(id:)` | Deletes locally or from the signed-in user's Firestore collection. |
| Offline Samples toggle | `changeSampleMode(_:)` | Changes the release source in Local Demo and refreshes. |
| Mark as Read/Unread | `setRead(id:releaseID:)` | Saves or clears the currently displayed release ID. |

## Add, rename and release detail screens

### [`ReleaseWatch/Views/RepositoryFormView.swift`](../ReleaseWatch/Views/RepositoryFormView.swift)

The form receives the shared model, an optional existing entry, and a `saved` callback. Its initializer seeds `@State` from that entry: on add both fields start empty; on rename it starts with the existing repository/name. The repository field is disabled for rename, so an existing document cannot accidentally change its identity.

`valid` enables Save only if `RepositoryID(repository)` succeeds and the display name is no more than 80 Swift characters. This is a quick visual check, not the only validation: `WatchlistViewModel` checks again before writing. The counter turns red over 80. The Save action starts the private async `save()` method; that method sets its own spinner state, clears any old form error, calls either rename or add, calls `saved(id)` only after success, and catches/display errors without closing the form. `defer` clears the form's saving flag on both success and failure.

```swift
private var valid: Bool {
    (try? RepositoryID(repository)) != nil && displayName.count <= 80
}
```

`RepositoryInput` receives `@Binding var text`, so edits are written into the form's `repository` state. Its URL keyboard, no-capitalization and no-autocorrection settings reduce typing friction; they do not replace `RepositoryID` validation. The examples are buttons that fill the input text; they do not bypass validation or automatically save.

### [`ReleaseWatch/Views/ReleaseDetailView.swift`](../ReleaseWatch/Views/ReleaseDetailView.swift)

The detail view receives the shared model and a stable `entryID`. Its computed `entry` looks up the latest model value each time the view updates, rather than holding an old copied entry. If the entry was removed, it shows a not-found message. If there is no release cached yet, it shows the associated failure or a waiting message and provides Retry Lookup.

When a release exists, `releaseContent` displays tag, optional separate title, date or an explicit “Publication date unavailable” message, the read-state label, and whether the data is a sample or when it was fetched. If the latest refresh failed, the error is shown beside the older successful cached release. Release notes are displayed as plain text, so Markdown markers can remain visible as in the screenshot. The GitHub link appears only when `safeURL` accepts it.

The read button decides whether to store the current ID or clear it:

```swift
let releaseID = entry.isUnread(latestID: cached.release.id)
    ? cached.release.id : nil
try await model.setRead(id: entryID, releaseID: releaseID)
```

The call is inside `Task`/`do/catch`; a save failure stays on the detail screen in `errorMessage`. To change the displayed release fields, update the model, decoding/tests and this view together. If a field should be saved in Firestore, also update the entry schema and rules; adding only a display label does not persist it.

## Models, validation and GitHub requests

### [`ReleaseWatch/Core/Models.swift`](../ReleaseWatch/Core/Models.swift)

This file has the app's value types and pure response logic. “Pure” means these functions can validate or transform supplied values without reaching the network or Firebase.

#### `RepositoryID`

`RepositoryID` creates one canonical identity from a typed repository or a supported HTTPS GitHub URL. It trims whitespace; for a URL it rejects non-HTTPS, non-github.com hosts, query/fragment, credentials and ports; it removes a trailing slash and optional `.git`; then validates exactly two path parts. The owner is 1–39 letters/numbers with single interior hyphens; the repo is 1–100 letters/numbers/period/underscore/hyphen. The total input cannot exceed 140 characters. It lowercases the accepted name.

`fullName` is the normalized `owner/repo`; `shortName` is just the repository component. `documentID` replaces `/` with `~`, since Firestore document IDs cannot contain a path separator. Both GitHub requests and Firestore document naming use this canonical ID to prevent duplicates.

```swift
public var documentID: String {
    fullName.replacingOccurrences(of: "/", with: "~")
}
public var shortName: String {
    String(fullName.split(separator: "/").last ?? "")
}
```

If you change accepted characters, examine URL parsing, both length limits, canonicalization, duplicate checks, document IDs and existing saved records. Add positive and negative cases to `CoreTests`; do not weaken validation only in the text field.

#### `GitHubRelease` and API field mapping

`GitHubRelease` is `Codable` and `Equatable`. API fields use snake_case, while Swift properties use camelCase. `CodingKeys` connects the two. The optional API fields `name`, `body` and `published_at` can be missing or `null`; `title` falls back to the tag, and `notes` uses a clear fallback sentence. `publishedDate` parses ISO-8601 text when present. `safeURL` accepts only an HTTPS URL whose host is github.com.

```swift
enum CodingKeys: String, CodingKey {
    case id, name, body
    case tagName = "tag_name", publishedAt = "published_at", htmlURL = "html_url"
}
```

If you add an API field, add a Swift property and its `CodingKeys` entry, update a JSON fixture/test, and show it in a view only if it is useful. If it should be persisted, separately decide whether it belongs in `WatchEntry`/Firestore; GitHub release response fields and saved watchlist fields are different schemas.

#### `WatchEntry`

`WatchEntry` is the saved follow. It conforms to `Codable` so JSON/Firestore can encode it, `Identifiable` so SwiftUI lists can identify a row, and `Equatable` so tests can compare a round trip. The initializer derives `id` from `RepositoryID.documentID`, stores normalized repository and trimmed display name, and records `createdAt` as seconds since 1970. `title` uses the display name when nonempty.

```swift
public func isUnread(latestID: Int64?) -> Bool {
    guard let latestID = latestID else { return false }
    return lastReadReleaseID != latestID
}
```

No fetched release means “unknown,” not unread. With a release, unread is based on API release ID, not tag text. Marking read stores that ID; marking unread sets it to `nil`. A newly published release gets a new ID and is unread automatically.

#### Errors, codec, cached result and refresh gate

`GitHubError` names invalid input, not found/no stable release, rate limit (optional reset time), generic HTTP status, malformed response and missing sample. Its `errorDescription` turns each case into UI text. Change both the enum/description and any matching status logic/tests if a new failure class is added.

`GitHubCodec.release(from:status:headers:)` lowercases header keys so server header casing does not matter. It decodes JSON only after a `200`; maps `404` to not-found; maps `429` and qualifying rate-limited `403` to `.rateLimited`; and turns other statuses into `.http`. A malformed `200` payload becomes `.invalidResponse`.

`CachedRelease` bundles the decoded release with fetch time and an `isSample` flag, so views can identify source and timestamp. `RefreshGate` protects against duplicate overlapping refresh passes when Firestore emits a cached snapshot followed by a server snapshot:

```swift
public mutating func begin() -> Bool {
    if active { pending = true; return false }
    active = true
    return true
}
public mutating func end() -> Bool {
    active = false
    let needsAnotherPass = pending
    pending = false
    return needsAnotherPass
}
```

One active refresh is allowed. Any number of overlapping requests set one `pending` flag; `end()` tells the model whether to make one more pass. This prevents cancelling an in-flight request for every snapshot.

### [`ReleaseWatch/Core/GitHubService.swift`](../ReleaseWatch/Core/GitHubService.swift)

`ReleaseFetching` is the small interface the watchlist needs: fetch the latest release for a `RepositoryID`. `GitHubService` implements that interface, so another fetching type could implement the same protocol. Separately, `GitHubService` injects its transport closure; `ServiceTests` use that closure to stub the network without making a real request.

The injectable transport is a closure returning `(Data, Int, [String: String])`: response bytes, HTTP status code, and headers. The initializer defaults to the real transport but tests can pass a fake one. This is dependency injection: the service accepts its network dependency rather than hard-wiring it in every method.

```swift
public typealias Transport = (URLRequest) async throws -> (Data, Int, [String: String])
private let transport: Transport
public init(transport: @escaping Transport = GitHubService.liveTransport) {
    self.transport = transport
}
```

`latest(for:)` builds only the fixed GitHub `/repos/{owner}/{repo}/releases/latest` endpoint, sets JSON/API-version/User-Agent headers, awaits transport, and sends bytes/status/headers to `GitHubCodec`. `liveTransport(_:)` uses `URLSession.shared.data(for:)`, requires an `HTTPURLResponse`, converts header keys/values to strings and returns the tuple. Network errors propagate to the model; the service does not fabricate a release.

When adding request headers or changing the endpoint, keep the host fixed and update `ServiceTests` to assert the exact URL/header. `FoundationNetworking` is imported conditionally for portable package tests on platforms where `URLSession` is in that module; Apple platforms use Foundation's URL loading APIs.

### [`ReleaseWatch/Core/LocalWatchStore.swift`](../ReleaseWatch/Core/LocalWatchStore.swift)

This is the Local Demo JSON file adapter. `load()` returns an empty array when the file does not exist; otherwise it decodes `[WatchEntry]` and lets corrupted data throw. `upsert` loads, removes the same ID, appends the replacement and saves. This avoids duplicate IDs. `delete` saves every entry except the requested one. `save` creates the parent folder and writes JSON atomically so an interrupted write is less likely to leave a half-written file.

```swift
public func upsert(_ entry: WatchEntry) throws {
    var entries = try load()
    entries.removeAll { $0.id == entry.id }
    entries.append(entry)
    try save(entries)
}
```

The store has an injected `url`, which is why tests can use a temporary location. Cloud failures do not call it as a fallback; Local Demo is a separately chosen mode. If the JSON format changes, consider backward compatibility and update the round-trip/corrupt-file tests.

## Local and cloud watchlist behavior

### [`ReleaseWatch/Services/WatchlistViewModel.swift`](../ReleaseWatch/Services/WatchlistViewModel.swift)

This is the largest coordination file. It owns the published list, successful cached releases, per-repository failures, global error/loading/busy state, sample toggle and refresh state. `@Published private(set)` means views may read these values but only the model should change them. The model is `@MainActor`, so the UI-facing state has one owner thread.

Dependencies include the `ReleaseFetching` service, `LocalWatchStore`, loaded sample dictionary, Firestore listener, refresh task and `generation` token. The default initializer uses the real GitHub service and chooses an Application Documents URL (with temporary-directory fallback) for Local Demo. It attempts to load `sample-releases.json`; a missing/invalid bundle file leaves the sample map empty.

#### `connect(sessionID:demo:)`: move into a session

If the UID and demo-mode flag are unchanged, it returns. Otherwise it removes the old Firestore listener, cancels an old refresh task, creates a new UUID generation, updates the identity/mode, resets refresh gate and in-memory list/result/error state, then handles the new mode:

- `nil` session: stop after clearing state.
- Local Demo: load the separate JSON store (show a read error if it is corrupt) and begin refresh.
- Firebase user: require configured Firebase, set loading state, and attach a listener to `users/{uid}/watchlist`.

The listener callback hops to `Task { @MainActor in ... }` and checks that its captured generation still equals the model's current generation. Old-session callbacks are ignored. It decodes each document through JSONSerialization/JSONDecoder, revalidates the repository and checks that the canonical ID matches both the saved `id` and Firestore document ID. It then prunes cached release/error entries for repositories no longer in the list and triggers a non-forced refresh. Listener or decode errors are visible instead of silently discarding them.

```swift
listener = Firestore.firestore().collection("users").document(sessionID)
    .collection("watchlist").addSnapshotListener { [weak self] snapshot, error in
        Task { @MainActor in
            guard let self = self, self.generation == token else { return }
            self.isLoading = false
            if let error = error { self.errorMessage = error.localizedDescription; return }
            do {
                self.entries = try (snapshot?.documents ?? []).map { doc in
```

The excerpt shows the asynchronous listener boundary and the point where snapshot documents are decoded. The code continues by turning each document into JSON, decoding `WatchEntry`, and checking `RepositoryID.documentID == entry.id == doc.documentID`. This rejects mismatched saved identities instead of treating them as another repository.

#### `startRefresh()` and `changeSampleMode(_:)`

`startRefresh()` stores a `Task` that calls `refresh(force: false)`. Changing Offline Samples is accepted only in Local Demo and when no write is busy. It cancels the old refresh, changes generation (invalidating late results), resets the gate/results/failure/cooldown maps and runs `refresh(force: true)` against the newly chosen source.

#### `refresh(force:)`: lookup, caching and stale-result checks

The method starts only when a session exists and `RefreshGate.begin()` succeeds. It captures the current generation, marks the model refreshing and uses `defer` to clear that flag and queue one more pass if a listener snapshot arrived during the work.

For every entry, it stops if the task was cancelled or generation changed. A **non-forced** pass skips an entry attempted less than 60 seconds ago. The attempt time is set before the fetch, so recent failures also have this cooldown. A normal manual refresh calls the default `force: true`, which bypasses that cooldown. There is no timer/background polling.

After a fetch, generation/task checks ensure the result still belongs to the active session and entry. On success, the model updates `releases` and clears the repository failure. On error, it updates `failures`; an earlier success remains in `releases`, so the detail screen can pair old content with the new error. Rate limits break out of the loop to avoid spending more requests against the same exhausted allowance.

```swift
guard uid != nil, refreshGate.begin() else { return }
let token = generation
isRefreshing = true
defer {
    if generation == token {
        isRefreshing = false
        if refreshGate.end() { startRefresh() }
    }
}
```

`fetch(_:)` selects the bundle dictionary when `useSamples` is true; a missing key throws `.noSample`. Otherwise it calls the injected live service. It never changes source silently.

#### Add, rename, read state, remove and persist

- `add(repository:displayName:)` prevents overlapping writes, requires a session and fewer than `maxEntries`, validates repository/deduplication/name, captures the generation, marks busy, fetches a stable release **before** saving (so a repo with no stable release is not added), persists, rechecks generation, updates local memory and returns the ID for navigation. Errors propagate to the form.
- `rename(id:displayName:)` finds the current entry and changes only its trimmed display name, then calls `update`.
- `setRead(id:releaseID:)` changes the optional last-read release ID and calls `update`. Passing `nil` means unread.
- `update(_:)` writes, checks generation, then replaces the in-memory value. `defer` clears busy only if this is still the same session.
- `remove(id:)` deletes from the local store or captured Firestore UID, checks generation, then removes entry/cache/failure from memory. The Firestore listener may also emit the new list.
- `persist(_:)` calls local upsert in Demo. In Firebase mode it encodes `WatchEntry` to JSON, converts it to a dictionary, and `setData`s the UID-scoped document. Optional `lastReadReleaseID == nil` is omitted by JSONEncoder; the rules permit it to be absent.
- `replace(_:)` removes any prior matching ID and appends the latest version, keeping one row per ID.
- `validName(_:)` trims and checks the 80-character display-name cap. `operationError(_:)` constructs an `NSError` with a readable localized description, which forms can catch and display.

The persistence split is explicit:

```swift
if localMode {
    try localStore.upsert(entry)
} else {
    let data = try JSONSerialization.jsonObject(with: JSONEncoder().encode(entry)) as? [String: Any] ?? [:]
    try await Firestore.firestore().collection("users").document(uid)
        .collection("watchlist").document(entry.id).setData(data)
}
```

`add` does its live/sample lookup before this step, then caches that fetched release for the new row. `rename` and `setRead` reuse the shared update/persist path, including the same local/cloud selection and session checks. If changing the saved shape, update the rules and serialization tests along with the model.

The `generation` UUID is a session/source token, not an account secret. It prevents a late network/Firebase response from an old user or from the old Local Demo source from repopulating a newly connected model. `isBusy`, `isLoading` and `isRefreshing` serve different UI needs: writes, initial cloud-list loading, and release refresh respectively.

## Rules, resources and project files

### [`Firebase/firestore.rules`](../Firebase/firestore.rules)

The rule path is `users/{uid}/watchlist/{repositoryID}`. The `owner()` helper requires a signed-in request whose UID equals the `{uid}` path segment. Reads and deletes are allowed only to that owner. Creates/updates also require `validEntry()`.

`validEntry()` limits allowed keys to `id`, `repository`, `displayName`, `lastReadReleaseID` and `createdAt`; requires the ID, repository, display name and creation time; checks the document ID equals `d.id`; checks basic string/number types and field lengths; and allows `lastReadReleaseID` to be absent, null or an integer. For updates, repository identity and creation time must match the existing record. This prevents a rename/read-state update from silently changing a follow's repository or creation timestamp.

**The current rules do not enforce a maximum count of documents per user.** The 10-follow cap is app-side validation and UI behavior. The rules enforce ownership and record shape/field constraints, including the 80-character display-name rule. Backend REST checks separately confirmed the current rules reject unsigned/cross-account access and an oversized display name; they did not verify the native app's Firebase SDK flow.

### [`ReleaseWatch/Resources/sample-releases.json`](../ReleaseWatch/Resources/sample-releases.json) and assets

`sample-releases.json` is a JSON dictionary keyed by normalized `owner/repo`. Each value uses GitHub API field names (`id`, `tag_name`, `name`, `body`, `published_at`, `html_url`) so it can decode as `GitHubRelease`. A Local Demo sample lookup requires the exact canonical repository key; a missing key becomes `GitHubError.noSample` rather than a fabricated response.

[`Assets.xcassets`](../ReleaseWatch/Resources/Assets.xcassets) contains the app icon set and accent-color set used by the app target. The icon asset's JSON maps iPhone and marketing slots to image files; the accent asset defines the SwiftUI tint color. `ReleaseWatch.entitlements` declares the app's Keychain Sharing access group using build settings (`AppIdentifierPrefix` and the bundle ID), not a hard-coded developer team.

### [`Package.swift`](../Package.swift), [`ReleaseWatch.xcodeproj/project.pbxproj`](../ReleaseWatch.xcodeproj/project.pbxproj) and [`Package.resolved`](../ReleaseWatch.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved)

`Package.swift` defines a portable `ReleaseWatchCore` library over `ReleaseWatch/Core` and a test target over `Tests`; its declared platforms are macOS 12 and iOS 16. This package is for core/test compilation. The iOS app is built by the Xcode project.

The Xcode target includes all 11 Swift files, the asset catalog, sample JSON and the entitlements file. It sets iOS 16 minimum, Swift 5 language mode, iPhone device family, bundle ID `com.student.ReleaseWatch`, app icon/accent asset names, automatic signing and `-ObjC`. Firebase is pinned to exact 10.9.0; the app links FirebaseAuth and FirebaseFirestore directly, with FirebaseCore available through the resolved Firebase dependency graph.

The project includes two relevant shell build phases. One copies `ReleaseWatch/GoogleService-Info.plist` into the app only if the local file exists, otherwise it removes any stale copied plist and leaves Local Demo available. The other works only in the build product's embedded-framework folder: it replaces `+` in a framework `CFBundleIdentifier` with `p` for the Firebase 10.9.0 gRPC compatibility issue observed with the newer Mac Xcode. It does not edit the Swift source or project input frameworks. `Package.resolved` locks exact package revisions selected by Swift Package Manager; keep it with the project after package resolution.

### [`README.md`](../README.md), setup and security notes

[`README.md`](../README.md) is the short project handoff and file map. [`SETUP_GUIDE.md`](SETUP_GUIDE.md) explains Mac setup and running; [`SECURITY.md`](../docs/SECURITY.md) covers client configuration and secrets; [`VALIDATION.md`](../docs/VALIDATION.md) distinguishes the completed build/backend evidence from the remaining native Firebase checks. The Firebase plist is ignored by Git and included only in the private handoff; never copy its values into this guide. No `.env` or GitHub token is required by the app.

## Tests and scripts

### [`Tests/CoreTests.swift`](../Tests/CoreTests.swift)

These tests use XCTest against pure/core code and a temporary file path. They cover:

- `testRefreshGateQueuesSnapshotDuringAnActiveRequest` — repeated overlapping starts produce one queued pass.
- `testRepositoryNormalizesURLsAndCase` and `testRejectsNonRepositoriesAndUnsafePaths` — canonicalization and invalid URL/path cases.
- `testDecodeOptionalNotesAndISODate`, `testMissingTitleBodyAndDateDoNotInventMetadata`, `testHTTPFailuresAreDistinctAndDoNotDecodeSuccess` — JSON optionality, fallback values and HTTP mapping.
- `testReadStateComparesIDsNotVersionStrings` — `nil`, same ID, and changed ID behavior plus Codable round trip.
- `testLocalStorePersistsCRUDAndDuplicateProtection` and `testBadLocalDataSurfacesInsteadOfSilentlyOverwriting` — temporary JSON store behavior and corrupt-file errors.

### [`Tests/ServiceTests.swift`](../Tests/ServiceTests.swift)

`testRequestTargetsOnlyFixedGitHubHost` injects a fake transport and checks the exact endpoint/Accept header, then decodes a response. `testNetworkFailurePropagates` checks a simulated offline error remains an error instead of turning into made-up data.

Run `swift test` from the project root to run these package tests. They do not compile the SwiftUI screens, Xcode project, Firebase modules, or app runtime.

### Scripts

- [`scripts/check-on-mac.command`](../scripts/check-on-mac.command) runs `swift test`, resolves Xcode packages, then builds a generic iOS Simulator target with code signing disabled, saving logs under `docs/build-logs`. A successful build does not launch the app or verify Firebase sign-in/Firestore from the iOS SDK.
- [`scripts/generate_project.py`](../scripts/generate_project.py) enumerates Swift sources, creates deterministic project object IDs, includes the assets/sample JSON/entitlements, pins Firebase 10.9.0, and writes the Xcode project, shared scheme and workspace. If adding/removing app Swift files, update/regenerate through this script rather than only editing the generated project. It also writes the optional plist-copy and embedded gRPC bundle-ID build phases described above.
- [`scripts/capture-report-screenshots.command`](../scripts/capture-report-screenshots.command) is an interactive Mac helper for additional **native Firebase** screenshots: cloud watchlist, cloud release/read-state after sign-out/in, duplicate validation and Firestore console. It assumes the app/simulator is already open and the user manually reaches each state. Screenshots alone do not verify all operations; compare them with actual app behavior and protect unrelated account identifiers.
- [`scripts/cloud_smoke_test.py`](../scripts/cloud_smoke_test.py) calls Firebase Authentication/Firestore REST endpoints using the local plist, creates temporary test accounts/records, checks CRUD/authorization/validation, and attempts cleanup. It changes real backend test data and is not a UI test. The recorded backend results already exist in `docs/cloud-smoke-results.json`; do not rerun casually or confuse its REST proof with the native Firebase SDK flow.
- [`scripts/package_for_khalid.py`](../scripts/package_for_khalid.py) builds a private delivery ZIP from Git-tracked files, then adds the ignored Firebase client plist and local build logs. It verifies the expected project/config identifiers and reads every archive entry back for equality. It is a packaging script that writes an archive; it is not needed to understand or build the app.
- [`Report/build_report.py`](../Report/build_report.py) creates the editable project report from the returned screenshots and recorded evidence. It is report tooling; it does not change app behavior or verify Firebase.

## Safe, typical changes

Before changing behavior, identify the source of truth, its UI text, server rule (if any), and related tests. These examples show the coupling in the current app.

### Change the maximum number of follows

The current cap is 10. It is enforced in the app, not by Firestore's rules:

1. Change `WatchlistViewModel.maxEntries` in [`WatchlistViewModel.swift`](../ReleaseWatch/Services/WatchlistViewModel.swift).
2. `add(repository:displayName:)` compares `entries.count` with that constant, but its error text currently spells out “10”; update that message too.
3. `WatchlistView` has a toolbar disabled condition with a hard-coded `>= 10` and the empty-state copy says “up to 10”; change both so the visible behavior/text match the constant.
4. Decide whether to add a maximum-count enforcement strategy to backend rules/functions if the limit must be secure against modified clients. Current Firestore rules do not count a user's documents.
5. Rebuild and manually try below, at, and above the chosen cap in both Local Demo and Firebase mode if Firebase mode is available. Add an automated test if the count logic is extracted into a testable core type.

Changing only the constant creates an inconsistent UI: `add` uses the new number but the toolbar can still disable at 10 and the screen/error copy can still claim 10.

**Proposed example—not applied:** to lower the app-side cap to five:

In `WatchlistViewModel.swift`, change the constant and the add error message:

```swift
static let maxEntries = 5
```

```swift
guard entries.count < Self.maxEntries else {
    throw operationError("Keep at most 5 repositories for this mini project.")
}
```

In `WatchlistView.swift`, change the Add toolbar button's modifier and the empty-state text at their existing locations:

```swift
.disabled(model.isBusy || model.isLoading || model.isRefreshing || model.entries.count >= 5)
```

```swift
Text("Add a public repository with a published stable release. You can follow up to 5.")
```

These are separate edits in the two named files, not one block to paste together. Rebuild, fill five entries, and verify that another add is blocked. The Firestore rules do not enforce this total count.

### Change the display-name length

The current maximum is 80. Keep four app touchpoints aligned:

1. `RepositoryFormView.valid` decides whether Save is enabled.
2. Its character counter/color text currently prints `/80` and turns red over 80.
3. `WatchlistViewModel.validName(_:)` trims and rejects longer values; its error message says 80.
4. `Firebase/firestore.rules` checks `displayName.size() <= 80`, which protects writes from other clients too.

Update all four and the backend smoke validation fixture (currently tests 81 characters) if changing the limit. `String.count` and Firestore's rules-side string size can count Unicode differently; test non-ASCII input at the boundary instead of assuming a multi-byte name matches ASCII behavior. Re-run the form check and rules/backend validation after a limit change.

**Proposed example—not applied:** for a 40-character cap, update each layer at its current location.

In `RepositoryFormView.swift`, replace the validity property:

```swift
private var valid: Bool {
    (try? RepositoryID(repository)) != nil && displayName.count <= 40
}
```

Update its counter and red-color threshold:

```swift
Text("\(displayName.count)/40 characters")
    .font(.caption)
    .foregroundColor(displayName.count > 40 ? .red : .secondary)
```

In `WatchlistViewModel.validName`, replace the guard, keeping the existing trimming and return:

```swift
guard name.count <= 40 else {
    throw operationError("Keep the display name within 40 characters.")
}
```

In `Firebase/firestore.rules`, change the existing display-name condition to this rule fragment and publish the updated rules:

```text
&& d.displayName is string && d.displayName.size() <= 40
```

Update the backend smoke check to send 41 characters for its rejected example. If only the app's limit is lowered, the server still accepts names of 41–80 characters from other clients. If the app limit is raised above 80 while the server rule stays at 80, the app can accept text that Firestore rejects. Keep both limits aligned and check existing records before tightening a rule.

### Change list sorting or unread behavior

- Sorting/filtering lives in `WatchlistView.visibleEntries`. The default is title order; the alternate sort uses release publication date descending and puts missing dates at `.distantPast`, then uses title as a tie-breaker. Update the picker tags and test with an entry missing a date if adding sort modes.
- Unread semantics live in `WatchEntry.isUnread(latestID:)`: no latest ID is unknown/false; otherwise it is unread exactly when `lastReadReleaseID != latestID`. The detail button stores the displayed release ID or `nil`; `WatchlistView` uses the same function for the filter/dot. Change these together and update `testReadStateComparesIDsNotVersionStrings`.
- If you change stored read-state representation, update `WatchEntry`, `setRead`, UI labels, JSON round-trip coverage and `firestore.rules` optional field/type validation. If renaming a Firestore field, old documents may need migration; changing Swift only does not rename cloud data.

**Proposed example—not applied:** to show newest release first when the list opens, change the default state from `false` to `true`:

```swift
@State private var newestFirst = true
```

The existing picker still lets the user switch back to Name. Entries without a publication date remain after dated entries; ties still fall back to title order. Rebuild and check both picker settings with a repository that has no date if you change that fallback.

### Change GitHub errors or request behavior

- Repository input rules are in `RepositoryID.init`. Add a failing and a succeeding case to `CoreTests` for every validation change.
- HTTP status/header mapping and user messages are in `GitHubCodec` and `GitHubError.errorDescription`. Update `testHTTPFailuresAreDistinctAndDoNotDecodeSuccess` and test rate-limit header casing.
- The endpoint/headers are in `GitHubService.latest`; update `ServiceTests.testRequestTargetsOnlyFixedGitHubHost`. Keep the host fixed; do not turn user input into a host or allow arbitrary release links.
- The refresh rule `Date().timeIntervalSince(attempt) < 60` is a 60-second cooldown only for **non-forced listener refreshes**. Manual refresh defaults to `force: true`, bypassing this cooldown. It is not a timer or periodic polling interval. To change behavior, update the conditional, test the listener/manual paths and keep the rate-limit stop behavior in mind.
- To add a GitHub response field, update `GitHubRelease` and `CodingKeys`, a JSON test/sample if relevant, and the view that displays it. Update Firestore schema/rules only if the new value will be stored with a watch entry.

### Retest after a change

For model/API/storage edits, run `swift test`; it exercises the portable package only. For SwiftUI, Firebase or Xcode project edits, use the Mac build helper and then launch the app. For Firestore schema/rule changes, test owner access, cross-account denial, old-record compatibility, and create/update/delete in a real Firebase test account. Keep build, backend REST tests, and native app runtime as separate evidence types.

## Connection to Labs 1–5

| Lab topic | Where it appears | What to be ready to explain |
|---|---|---|
| Lab 1: Swift basics | `Models.swift`, `WatchlistViewModel.swift`, `GitHubService.swift` | `let`/`var`, strings and IDs, optionals, `guard`, functions, enums/switches, loops, closures, tuples, errors and async work. The transport tuple is `(Data, Int, [String: String])`. |
| Lab 2: types and SwiftUI elements | `Models.swift`, all Views | Structs for release/follow data, classes for observable models, protocol conformance, `View`, Text/Button/List/Form/Image, modifiers and reusable subviews. |
| Lab 3: state, binding and navigation | `AppRootView.swift`, `RepositoryFormView.swift`, `WatchlistView.swift` | Which view owns `@State`, why `$repository` is a binding, where `@StateObject` is created, why children use `@ObservedObject`/`@EnvironmentObject`, and how `NavigationStack`/`NavigationPath` moves to a release. |
| Lab 4: Firebase | `FirebaseSetup.swift`, `AuthViewModel.swift`, `WatchlistViewModel.swift`, `firestore.rules` | Optional Firebase startup, email/password calls, account-scoped CRUD, snapshot listener, listener removal, rule ownership and validation. Native SDK interaction remains unverified by the current screenshots. |
| Lab 5: observable state and JSON | `GitHubService.swift`, `Models.swift`, view models | `URLSession`, HTTP response/status/header handling, `Codable`/`CodingKeys`/`JSONDecoder`, `ObservableObject`/`@Published`, and SwiftUI redraws. |

The app intentionally does not force every lecture demonstration into product behavior. Console input, force-unwrapping, bitwise operators, alternate loop forms and unrelated closure examples can be explained from the course material without adding them to this iPhone app.

## Viva questions to practise

1. **Why is `RepositoryID` separate from the form?** It gives every entry one normalized identity and can be tested without SwiftUI; the form and GitHub path use the same validated value.
2. **Why store the release ID as read state instead of the tag?** Tags are display strings and can vary; a stable API release ID indicates whether the exact latest release was read.
3. **What do `@StateObject` and `@ObservedObject` mean here?** The root creates/owns the watchlist model; child views observe the same instance without creating replacements.
4. **What does `$repository` do?** It passes a binding to the form-owned text state so `RepositoryInput` can edit it.
5. **Why is there a generation UUID?** It distinguishes the current session/source from an older async operation, so a late response cannot repopulate a new user's list.
6. **Why does `RefreshGate` have a pending flag?** Multiple snapshots during one request need only one follow-up refresh; it avoids cancelling the active request repeatedly.
7. **Does the 60-second check block the manual Refresh button?** No. It applies to non-forced listener refreshes; the manual call uses `force: true` by default.
8. **What happens on a failed refresh after one success?** The previous release remains visible with a separate failure message; the app does not silently substitute samples.
9. **How is Local Demo different from Firebase mode?** It uses a local JSON file and `local-demo` sentinel; it does not call Firestore or prove cloud login/persistence.
10. **Why is a backend REST pass not proof that the iOS app works with Firebase?** REST tests exercise backend endpoints/rules, not Firebase Apple SDK configuration, app authentication UI, native Firestore writes or simulator runtime.
11. **Why inject the GitHub transport?** Production uses URLSession; tests can supply fixed data/status/headers or a network error and verify behavior without internet.
12. **What must change if you add a saved field?** Update the Swift model/encoding, Firestore rule key/type/validation, test fixtures and read/write/display paths; plan for older documents that do not have it.

## What has and has not been verified

The returned Mac logs show **11 core tests passed** and an iOS Simulator target build succeeded with Firebase 10.9.0 resolved. The build log identifies simulator SDK 26.5 and Xcode build number 17F113; its exact Xcode marketing version was not recorded. Separate Firebase backend REST checks passed. The six returned app screenshots show Local Demo storage with live GitHub responses; they do **not** show native Firebase sign-in or cloud watchlist persistence. A signed physical-device build is also not established. Keep those evidence limits explicit when describing the project.
