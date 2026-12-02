# Release Watch delivery review

## 2 December returned-build update

Khalid's returned logs record a successful generic iOS Simulator build (SDK 26.5, Xcode build 17F113, signing disabled) and 11 passing Mac XCTest cases. His project/generator changes and Package.resolved were reviewed and preserved byte-for-byte. No app Swift source changed. The six returned native images show Local Demo with live GitHub release data. Native Firebase cloud flow and signed physical-device builds remain unverified. See BUILD_EVIDENCE.json and VALIDATION.md.

The following records the earlier source review before that returned Mac build.

Review scope: current Core, Services, Views, Firebase rules and classic Xcode project. No Swift implementation files changed during this review.

## Earlier findings resolved

- **Snapshot refresh race:** `Core/Models.swift` now defines `RefreshGate`; `Services/WatchlistViewModel.swift` queues a nonforced pass after the active refresh completes instead of cancelling it for each collection snapshot. Session and sample-source changes reset the gate and generation identifier. Old completions cannot repopulate a new session. The root implementation agent reports regression tests for gate behavior passing as part of 11 Swift core tests.
- **Remove confirmation:** `Views/WatchlistView.swift` captures the presented entry through `confirmationDialog(..., presenting: deleting)` instead of reading mutable optional selection after dismissal. The action uses the captured ID.

## Final configuration checks performed

- Regenerated the project with all **11 current Swift files** included exactly once in its Sources build phase.
- Parsed the generated OpenStep project structure and checked every object reference and all source/resource paths.
- Checked shared scheme/workspace XML, keychain entitlement plist, asset JSON and icon file existence.
- Confirmed the Firebase plist is optional in the build: it is copied by the final script phase, not a required nonexistent resource reference. The student's own configuration may be present locally; no values are reproduced here.
- Verified deterministic regeneration: repeating the generator without source changes produces an identical project file.
- Confirmed object version 56, iOS 16.0, Swift 5 language mode, Firebase Core/Auth/Firestore exact 10.9.0, automatic signing without a fixed team, and the intended bundle identifier.

## Data and session review

Current JSON-to-Firestore encoding matches the rule schema: creation time is numeric, release IDs are integers, and nil read state is omitted and allowed. Writes capture the intended user's collection before suspension; generation checks discard stale snapshot/API completions. Sign-out clears the watchlist state and removes its listener. Local Demo is a separate local file and is labeled separately from Firebase. API failures keep an older successful response visible together with its failure message; bundled snapshots are labeled samples.

No additional concrete source-level blocker was found in the reviewed version. This is a read-only source review, not a general guarantee of application correctness.

## Verification limits and final lab gate

The root agent reports 11 portable Swift tests and Swift 5 frontend parsing passing. `docs/cloud-smoke-results.json` separately records real backend checks. Neither a portable core test nor a REST backend check proves the SwiftUI/Firebase iOS SDK integration was compiled or run.

The remaining gate is Xcode on an Apple host: resolve the pinned package, build the target, launch it in the intended simulator/device, sign in, complete live lookup and Firestore CRUD, then sign out and test another account. Capture genuine screenshots from that run for the printed report. The existing concept images are design references and must not be passed off as implementation screenshots. The app has not been Apple-typechecked or visually exercised by this review.
