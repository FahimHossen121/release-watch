# Release Watch

SwiftUI app for following public GitHub repositories and reading their latest stable releases. Sign-in and cloud watchlists use Firebase; Local Demo and offline samples are separate modes.

## Mac handoff

Use the **full private ZIP** and open `ReleaseWatch.xcodeproj` in Xcode 14 or later. The ZIP should include the student's `ReleaseWatch/GoogleService-Info.plist`. That plist is intentionally ignored by Git, so a public clone does not contain it; if using a public clone, obtain the plist separately and put it at that exact path.

The project already targets iOS 16 and pins Firebase **exactly 10.9.0**, matching the supplied Xcode 14 reference. The existing Firebase project is `release-watch-2bc80`, with app bundle ID `com.student.ReleaseWatch`, Email/Password Authentication, Firestore, and its watchlist rules already set up and REST-checked. Do not recreate Firebase. The app's optional plist copy phase handles the configuration file; do not add a duplicate resource entry.

Follow [Khalid's Mac handoff](docs/KHALID_HANDOFF.md) for the build, app checks, screenshots, and files to return. Native Xcode build and app runtime have not yet been verified.

## Project map

- `ReleaseWatch/Core`: repository validation, models, GitHub requests and local demo storage.
- `ReleaseWatch/Services`: authentication, watchlist and Firebase startup.
- `ReleaseWatch/Views`: sign-in, watchlist, forms and release details.
- `Firebase/firestore.rules`: per-user watchlist access rules.
- `Tests`: portable tests; they do not build the iOS app.
- `Report`: report draft and runtime evidence instructions.

The app does not need a GitHub token. Read [Security](docs/SECURITY.md) before packaging or sharing configuration files.
