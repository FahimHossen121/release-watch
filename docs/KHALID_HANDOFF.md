# Mac build and app handoff

**Return received 2 December:** the simulator build succeeded, 11 tests passed, and six native screenshots were supplied. The screenshots use Local Demo with live GitHub requests. The remaining app-level verification is Firebase sign-up/sign-in, Firestore CRUD and persistence; it is not established by Local Demo. See VALIDATION.md for the current record. The instructions below remain available for rerunning checks.

## What to use

Please use the **full private ZIP**, the `ReleaseWatch.xcodeproj` inside it, and the included student Firebase plist at `ReleaseWatch/GoogleService-Info.plist`. The plist is excluded from Git. If you use the public repository `FahimHossen121/release-watch` instead, ask Fahim for the plist separately and place it at that path before building.

Firebase is already configured: project `release-watch-2bc80`, bundle ID `com.student.ReleaseWatch`, Email/Password Authentication, Firestore watchlist, and account-scoped rules. Backend REST checks passed. Please do not create a replacement Firebase project or edit rules to work around a build error. The `references` rules in the other project are for CiteCopy; they are not Release Watch rules.

Use Xcode 14 or later and an iOS 16+ simulator. The project pins Firebase Core, Auth and Firestore to exact version **10.9.0**, matching the supplied Xcode 14 reference. Wait for package resolution, then run:

```sh
bash scripts/check-on-mac.command
```

This runs the portable Swift tests, resolves packages, and builds the iOS simulator target. Keep the generated `docs/build-logs` files and report the Xcode version used. If anything fails, send the exact error and logs; please do not upgrade Firebase or invent a new setup.

## App checks

Launch the app and register a demo email account from inside the app. Add these repositories using live GitHub lookup:

- `obsidianmd/obsidian-releases`
- `realm/SwiftLint`
- `rxhanson/Rectangle`

Then rename one entry, mark a release read, test the unread filter, sign out and back in to confirm persistence, and delete an entry. Also try adding a duplicate and an invalid repository to check validation. Keep the live-source labels visible. Do not enter any existing personal password into the demo account.

Capture genuine app and Firebase-console screenshots using `bash scripts/capture-report-screenshots.command`. Save all six PNGs with the names and framing described in [Report/screenshots/README.md](../Report/screenshots/README.md). Do not substitute concept art or sample-mode screens for live results.

## Please return

- Six named PNG screenshots in `Report/screenshots/`.
- The `docs/build-logs/` output from the build helper.
- The Xcode version, simulator/device model and iOS version.
- A short note confirming which app checks passed, plus exact errors for anything that failed.

**Current validation limit:** Native build and app screenshots have now been supplied. Native Firebase sign-in and cloud CRUD still require a separate check. The backend REST checks passed.
