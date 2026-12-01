# Release Watch

The user approved the GitHub release tracker and its indigo native iPhone mockup, then requested implementation following the lab-tested friend reference. The friend reference is evidence of build settings, not the source of user data or project behavior.

## Main flow
Email sign-in → watchlist → add a public owner/repo → fetch latest published stable release → detail → mark read. Rename or remove follows, filter unread and refresh manually. A repository with no release or a failed request gets an explicit state, not a fabricated version. Missing dates/notes remain unavailable.

## State and storage
WatchEntry has canonical repository identity, custom display name, created timestamp and lastReadReleaseID. Unread means a successfully decoded latest release ID differs from lastReadReleaseID. No latest release means unknown, not unread. A read action always marks the actual release being displayed.

AuthViewModel owns session state. WatchlistViewModel owns the collection listener, tasks and GitHub cache. A session generation token prevents results from an old session entering a new user's view. Writes wait for server acknowledgment before showing success; errors remain visible. Demo persistence is a separate local JSON file and never silently backs up a failed cloud write. Leaving demo clears in-memory state but retains its local file for the next explicit demo visit.

GitHubService uses URLSession and strict owner/repo validation. Cache freshness is timestamped; no background polling. Normal refresh makes one latest-release request per followed repository. A short cache reuse window avoids duplicate calls after snapshot updates. Rate-limit errors surface a reset time when available. Non-GitHub release links from responses are not opened. Sample mode is explicitly selected and uses bundled real responses; unmatched repos get an explicit no-sample state.

## Compatibility and deliverables
Conventional Xcode 14 project, iOS 16 deployment, Swift 5.7 features, exact Firebase 10.9.0 products Core/Auth/Firestore. Use the lecture's observable model pattern without its source-code deletion workaround. No #Preview, SwiftData, @Observable or iOS 17-only UI. Source tree and ZIP include a Swift package for core tests, Firestore rules, setup, lab coverage and demo/viva notes. Firebase configuration must be supplied by the student. No form submission, publishing or reuse of the friend's cloud project.

## Validation boundary
Portable Swift tests and syntax parsing can run on Linux. They do not validate SwiftUI/UIKit types, Apple simulator rendering, Xcode dependency resolution or Firebase live behavior. Those must pass on a Mac with the student's own Firebase configuration before claiming lab readiness.
