# Release Watch

SwiftUI app for following public GitHub repositories and reading their latest stable releases. Sign-in and cloud watchlists use Firebase; Local Demo and offline samples are separate modes.

## Mac handoff

Use the **full private ZIP** and open `ReleaseWatch.xcodeproj` in Xcode on the Mac. The ZIP should include the student's `ReleaseWatch/GoogleService-Info.plist`. That plist is intentionally ignored by Git, so a public clone does not contain it; if using a public clone, obtain the plist separately and put it at that exact path.

The project already targets iOS 16 and pins Firebase **exactly 10.9.0**, following the supplied lab reference. The returned build uses simulator SDK 26.5 and Xcode build 17F113; its exact Xcode marketing version was not recorded. The existing Firebase project is `release-watch-2bc80`, with app bundle ID `com.student.ReleaseWatch`, Email/Password Authentication, Firestore, and its watchlist rules already set up and REST-checked. Do not recreate Firebase. The app's optional plist copy phase handles the configuration file; do not add a duplicate resource entry.

Follow [Khalid's Mac handoff](docs/KHALID_HANDOFF.md) for the build, app checks, screenshots, and files to return. Khalid's returned simulator build succeeded and all 11 tests passed. Six native screenshots show Local Demo with live GitHub requests. Native Firebase sign-in and cloud persistence were not demonstrated in the returned material. See [build evidence](docs/BUILD_EVIDENCE.json) and [validation](docs/VALIDATION.md).

## Project map

- `ReleaseWatch/Core`: repository validation, models, GitHub requests and local demo storage.
- `ReleaseWatch/Services`: authentication, watchlist and Firebase startup.
- `ReleaseWatch/Views`: sign-in, watchlist, forms and release details.
- `Firebase/firestore.rules`: per-user watchlist access rules.
- `Tests`: portable tests; they do not build the iOS app.
- `Report`: project report, six native screenshots and runtime evidence notes.

The app does not need a GitHub token. Read [Security](docs/SECURITY.md) before packaging or sharing configuration files.

## Project report

The completed report with the six returned screenshots is in `Report/ReleaseWatch_Project_Report_2207007.pdf` (editable DOCX alongside it). Its results distinguish the successful simulator run and backend REST checks from the remaining native cloud check. The source includes Khalid's tested build configuration and locked package resolutions.

## Setup and code explanation

- [Step-by-step Mac setup](documents/SETUP_GUIDE.md): files, Xcode, Firebase configuration, running and checking the app.
- [Code explained in small blocks](documents/CODE_EXPLAINED.md): file map, data flow, SwiftUI/Firebase/JSON code and practical changes for the viva.
