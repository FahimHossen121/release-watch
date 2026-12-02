# Release Watch: Mac setup guide

This guide takes you from the project files to a running iOS simulator app and a real Firebase account check. It is written for a Mac with Xcode installed. The app needs internet access for Swift Package Manager, Firebase, and live GitHub release lookups.

## 1. Get the project onto the Mac

Use either the full private ZIP supplied by Fahim or a fresh public GitHub clone. The ZIP is the easiest option for the existing Firebase setup.

### Option A: private ZIP (recommended for Fahim's Firebase project)

1. Copy the complete private ZIP to the Mac and extract it.
2. Open the extracted project folder in Finder. It should contain `ReleaseWatch.xcodeproj`, `ReleaseWatch/`, `Firebase/`, `scripts/`, and `docs/`.
3. Confirm that `ReleaseWatch/GoogleService-Info.plist` is present. The private ZIP includes the app's Firebase client configuration.

### Option B: public GitHub clone

In Terminal, choose a folder where you want the project and run:

```sh
git clone https://github.com/FahimHossen121/release-watch.git
cd release-watch
```

The plist is intentionally excluded from Git. Ask Fahim for the private app configuration and place that file at `ReleaseWatch/GoogleService-Info.plist` before building. Do not use a Firebase plist from another app or account.

In either case, use a real Mac. This workflow does not require a virtual machine or a paid cloud Mac service. The app has no `.env` setup, and it does not need a GitHub API token. The plist is client configuration; `.gitignore` excludes it along with private keys and service-account files. See [Security](../docs/SECURITY.md) before sharing project files.

## 2. Check Xcode and open the project

In Terminal, go to the project folder (the one containing `ReleaseWatch.xcodeproj`) and check the selected Xcode installation:

```sh
xcodebuild -version
xcode-select -p
```

The returned build was made with Xcode build `17F113` and iOS Simulator SDK `26.5`. Its Xcode marketing version was not recorded. Xcode versions older than this returned setup have not been verified with the locked dependencies, so do not assume older versions will work. If the Mac has multiple Xcode installations, select the intended one in Xcode > Settings > Locations > Command Line Tools, then run the checks above again.

Open **`ReleaseWatch.xcodeproj`** in Xcode. Do not open `Package.swift` as the app project. If Xcode asks whether to trust or open the project, choose Open. Wait for Swift Package Manager to finish resolving dependencies before building. The project uses iOS 16.0 as its minimum deployment target and pins Firebase to exactly 10.9.0; leave that version unchanged for this setup.

## 3. Build and run on an iOS simulator

1. In the Xcode toolbar, select the **ReleaseWatch** scheme.
2. Select an installed iPhone simulator. The app targets iOS 16.0 or later; the returned build used a newer simulator SDK.
3. Press **Command–R** and wait for the app to launch.

For a repeatable build check, run this from the project folder in Terminal:

```sh
bash scripts/check-on-mac.command
```

This helper runs the portable Swift tests, resolves the pinned packages, and builds the simulator app without code signing. It writes build logs under `docs/build-logs/`. The returned Mac build succeeded and its portable suite reported 11 passing tests. Those results do not establish that Firebase sign-in and cloud operations work inside the running app; complete the app checks below separately.

If the Mac has no suitable simulator installed, open Xcode > Settings > Platforms and install an iOS Simulator runtime, then select one in the toolbar. The simulator is the verified target for this project. A physical iPhone is optional and needs a signing team and compatible device; a signed device build has not been verified.

## 4. Check Firebase in the app

Fahim's Firebase project is already configured. **Do not create a replacement project for this handoff.** The existing project is `release-watch-2bc80`; its registered iOS app uses bundle ID `com.student.ReleaseWatch`, Email/Password Authentication is enabled, Firestore is set up, and the account-scoped rules are published. Backend REST checks have passed, but the native Firebase SDK flow in the app still needs this Mac check.

1. If you are using a public clone and need the existing app configuration, sign in to Firebase Console with the account that has access to Fahim's project. Open project `release-watch-2bc80`, then **Project settings** > **General**. Under **Your apps**, select the iOS app with bundle ID `com.student.ReleaseWatch` and download `GoogleService-Info.plist`. Copy it into the project's `ReleaseWatch/` folder, keeping the filename exactly `GoogleService-Info.plist` (no spaces). The private ZIP already includes this file, so skip this step when it is present.
2. Start the app and choose the email/password account creation option.
3. Create a temporary demo account using an email address you can access and a new password. Do not use a personal account password.
4. Sign in and add a public repository, for example `realm/SwiftLint` or `rxhanson/Rectangle`. Keep Offline Samples off to check live GitHub lookup.
5. Open an entry and mark its latest release as read. Return to the watchlist and try the unread filter and the sort control.
6. Rename an entry, add another repository, and remove one entry. If convenient, also try a duplicate or invalid repository and confirm the app displays a validation message.
7. Sign out, sign back into the same temporary account, and confirm that the remaining watchlist and read state return. This checks that the app is using Firebase rather than Local Demo storage.
8. Sign out when finished. Remove the temporary test account and records if they are no longer needed.

Keep the app labels visible when reporting results: **Local Demo** stores its list on that device and is not evidence of Firebase. Offline Samples show bundled data and are not evidence of a live GitHub request. The returned screenshots show Local Demo with live GitHub data; they do not show native Firebase sign-in or cloud persistence.

## 5. Capture the additional Firebase evidence

The six screenshots already returned by Khalid are preserved as `01` through `06`. After completing the native Firebase checks above, run:

```sh
bash scripts/capture-report-screenshots.command
```

Follow the helper's prompts and the current shot descriptions in [Report/screenshots/README.md](../Report/screenshots/README.md). It saves the additional native cloud evidence as `07` through `10` without replacing the returned six images. Use a throwaway account, and keep passwords and unrelated account details out of screenshots. Capture only real app and Firebase Console results; do not label Local Demo or backend-only checks as native Firebase proof.

## 6. Send back the results

Return the `docs/build-logs/` folder, the Xcode version/build number, simulator model and iOS version, and a short note stating which app checks passed. Include exact error text and the relevant log if something fails. The screenshot helper's `07` through `10` files are useful evidence when the Firebase app checks were completed.

## Troubleshooting

- **Xcode cannot resolve packages:** Confirm the Mac has internet access, wait for resolution to finish, and check that Firebase remains at exact version 10.9.0. Do not upgrade the package to work around an error. First-time Firestore compilation can take several minutes.
- **The app reports missing Firebase configuration:** Confirm the filename and location are exactly `ReleaseWatch/GoogleService-Info.plist`. For a public clone, obtain the correct file privately from Fahim. This file is ignored by Git.
- **A duplicate plist or duplicate output build error appears:** Keep the plist at the source path above. The project already has an optional copy build phase. Do not add the plist again under Copy Bundle Resources.
- **Firebase says the app or bundle ID does not match:** The registered app must use `com.student.ReleaseWatch`. Do not change the bundle ID for this handoff.
- **Firebase permission denied:** Confirm that you signed into the intended demo account and that the existing published rules are in place. Do not loosen the rules or copy rules from another project to get past the error. Report the exact message.
- **A framework bundle identifier error appears:** The project already includes a build phase that adjusts the affected Firebase gRPC framework identifier in the built app. Keep Firebase at 10.9.0 and send the build log if the error remains; do not edit Firebase SDK source files.
- **GitHub lookup is rate-limited:** The unauthenticated public GitHub API has a per-IP limit, so a shared network can run out of requests. Wait before trying again and retain any rate-limit message. The app does not need a GitHub API key; do not add one.
- **Signing error on a physical iPhone:** Physical-device signing was not verified. The simulator is the verified target for this project. For a device attempt, select an appropriate personal signing team in Xcode and report the exact error.

## Optional: configure Firebase for a different app owner

These steps are only for someone who needs to run a separate copy with their own Firebase account. They are **not needed for Fahim's private ZIP or the public clone when Fahim supplies the existing plist**. Do not recreate `release-watch-2bc80` for Khalid's handoff.

1. In Firebase Console, create a project under your own account and add an **Apple/iOS app** with bundle ID `com.student.ReleaseWatch`.
2. Download that app's `GoogleService-Info.plist` and place it at `ReleaseWatch/GoogleService-Info.plist` in the project.
3. In Firebase Authentication, enable the **Email/Password** provider.
4. Create a **Cloud Firestore** database. Choose a location suitable for your own project; the existing project uses `nam5`.
5. Publish the rules from [`Firebase/firestore.rules`](../Firebase/firestore.rules) in that project's Firestore Rules tab. These rules scope each watchlist to its signed-in owner under `users/{uid}/watchlist/{repositoryID}`. Do not substitute unrelated sample rules or make the database public.
6. Reopen/build the Xcode project and complete the native account, CRUD, and sign-out/sign-in persistence checks above. Do not put a Firebase service-account key or administrator credential in the app; the downloaded iOS plist is client configuration, not an admin key.
