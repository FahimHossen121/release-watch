# Release Watch — setup and delivery

## Lab-compatible project

Open `ReleaseWatch.xcodeproj` on a Mac. The project targets **iOS 16.0**, uses Swift 5.7-compatible code, and pins **Firebase 10.9.0** through Swift Package Manager, matching the supplied friend's setup for Xcode 14.0. Keep the package rule **Exact Version 10.9.0**. Do not upgrade it on the lab machine without testing the new toolchain. The direct products are FirebaseAuth and FirebaseFirestore; FirebaseCore is available transitively. The returned successful build uses simulator SDK 26.5 / Xcode build 17F113, with the shared Package.resolved retained. Older toolchains have not been retested against those resolved revisions.

Let package resolution finish, choose an installed iOS 16 simulator and press **Command–R**. Simulator builds normally do not require a paid developer account. For a physical iPhone, select your signing team, enable Developer Mode where required, and confirm the phone supports the deployment target. If you change the bundle ID, register that same ID in Firebase.

## Firebase setup already completed

The student's Firebase project is **`release-watch-2bc80`**, on the **Spark** plan. Its registered Apple app uses **`com.student.ReleaseWatch`**. Email/Password Authentication is enabled, a Standard Firestore database exists in **`nam5`**, and the account-scoped rules in `Firebase/firestore.rules` are published. The student's own configuration is at **`ReleaseWatch/GoogleService-Info.plist`**; the friend's plist is not used. There is no need to recreate this project.

The Xcode project has an **optional-copy build phase** for that exact source path. Keep the plist there. Do **not** drag another copy into Copy Bundle Resources: that can produce a duplicate-output build error. If it is missing from a transferred package, download this app's plist from [Firebase Console](https://console.firebase.google.com/) and restore it to that source path.

Backend REST checks passed for two temporary test accounts: sign-up/sign-in, own-record create/read/rename/mark-read/delete, rejection of unauthenticated and cross-account access, and rejection of an 81-character display name. Test records and accounts were cleaned up. See `cloud-smoke-results.json`. These are real backend tests, **not a native iPhone app test**.

On the Mac, run the app and create your own demo account. Add, rename, mark read, remove, and sign back in to confirm the native Firebase SDK flow. The record ID uses `owner~repo`, avoiding the slash in `owner/repo`. No passwords, service-account files or administrator credentials belong in the app.

## Demo versus real operation

Without Firebase configuration, use the app's explicitly labeled **local demo mode**. It saves a separate local watchlist; it does not prove Firebase works. Live GitHub requests and bundled sample responses are also separate modes. Use sample responses only when clearly identified, and show a live lookup during the final demonstration when internet is available.

GitHub's unauthenticated public API is limited per IP, so a shared lab network can exhaust its allowance. Refresh manually, respect rate-limit messages, and use cached timestamps to distinguish older results. A repository can be public yet have no published stable release.

## Troubleshooting and delivery gate

- Package failure: check network access and the exact package version, then resolve packages again. First Firestore compilation may take several minutes.
- Missing plist: restore the source path above and check the bundle ID and optional-copy phase. Missing permissions: confirm the signed-in account and the published rules.
- Auth persistence errors: check Signing & Capabilities; the lecture recommends **Keychain Sharing**. If adding it, use Xcode's capability controls and a signing team appropriate to the target.
- Do **not** delete or replace Firebase SDK source files using the old lecture workaround. Preserve the exact dependency and diagnose the actual compiler error.

Before delivery, run the app on the presentation machine, verify native live GitHub and Firebase CRUD, capture real screenshots, and print the report required by the notice. The cloud backend is verified as described above. Khalid returned a successful **Xcode simulator build**, 11 passing Mac core tests and six native app screenshots. Those screenshots use Local Demo with live GitHub requests. The **native Firebase SDK sign-in and Firestore workflow remain unverified** by the returned material. Portable tests and backend REST checks do not replace that gate.
