# Release Watch validation and delivery status

Updated 2 December 2026 after inspecting Khalid's returned ReleaseWatch.zip. The original ZIP is preserved separately; the native Swift app files are unchanged from the initial handoff.

## Verified from the returned material

- The xcodebuild log ends with **BUILD SUCCEEDED**, targeting generic iOS Simulator with CODE_SIGNING_ALLOWED=NO.
- The log identifies iPhoneSimulator26.5.sdk and Xcode build 17F113. The Xcode marketing version and exact simulator device model were not explicitly recorded.
- The Mac test log records **11 tests and zero failures**. The trailing Swift Testing message saying zero tests is a separate runner; it does not replace the 11 passing XCTest cases.
- Firebase resolves at exact 10.9.0. The shared Package.resolved is retained.
- Six unchanged app screenshots show the sign-in interface, empty Local Demo watchlist, Add Repository form, populated watchlist, SwiftLint release details and Local Demo account menu. Offline Samples is off in the watchlist captures; the list and details show fetched live GitHub release information.
- Khalid's project fixes are retained: SwiftPM minimum platforms, removal of a redundant direct FirebaseCore package product, and a build-output-only gRPC framework bundle-identifier compatibility phase. No app Swift files were changed.

## Firebase evidence boundary

The student's own plist is unchanged. Auth, Firestore and account-scoped rules were configured, and separate live REST checks passed authentication, CRUD, isolation and data validation. The returned watchlist/account screenshots explicitly use **Local Demo**, which does not use Firebase. They do not prove native email sign-in, Firestore CRUD or cloud persistence. Those app-level checks remain outstanding; no Firestore-console or validation-error screenshot was returned.

## Report and delivery

The report includes all six genuine returned images, the successful Mac build/test results, and the remaining native cloud limitation. It contains no screenshot placeholders. Screenshot hashes and build facts are in BUILD_EVIDENCE.json; original raw build logs are retained locally in docs/build-logs and excluded from Git. The updated private delivery ZIP includes those logs and the own Firebase client plist. Public GitHub excludes the plist, credentials, local VM, raw incoming archive, private paths and reference material.

Only a simulator build is verified. A signed physical iPhone build and framework signing remain untested. All local VM/display/proxy processes were stopped at the user's instruction; they have not been restarted. No course form or project submission was made.
