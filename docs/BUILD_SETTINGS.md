# Xcode project settings

The generated project uses classic Xcode groups (object version 56), Swift 5 language mode, iOS 16.0 minimum, an iPhone portrait app and automatic signing without a preset team. Set your own team for a physical device. The shared ReleaseWatch scheme runs the app; portable core tests run separately with `swift test` from this project folder.

Firebase Auth and Firestore are direct package products from **exact 10.9.0**, following the friend reference. FirebaseCore is supplied transitively and remains imported by app startup. `-ObjC` is linked. Khalid's returned generic simulator build succeeded with SDK 26.5 (Xcode build 17F113); see BUILD_EVIDENCE.json.

Add your own Firebase configuration at `ReleaseWatch/GoogleService-Info.plist`; its iOS bundle identifier must be `com.student.ReleaseWatch`. The optional-configuration build phase copies this file into the bundle only when present. An absent plist does not break resource copying; the app offers explicit Local Demo. The file is not hard-coded as a required Xcode resource, so do not add another copy to Copy Bundle Resources. A previous built configuration is removed from the app product when the source plist is absent. No friend's configuration or account is copied.

Keychain Sharing is declared for the app's own bundle access group, as suggested by the lab setup sheet. There are no hard-coded team identifiers. Package resolution requires internet access on the Mac. No SDK-source edits from old setup workarounds are applied.

To regenerate after adding Swift files, run `python3 scripts/generate_project.py` on the Mac (or `python scripts/generate_project.py` on Windows). The script enumerates current source files and produces deterministic IDs. It does not edit Swift sources. The existing app icon and accent assets must remain in `ReleaseWatch/Resources/Assets.xcassets`. After regeneration, reopen `ReleaseWatch.xcodeproj`.

## Returned Mac compatibility fix

The final build phase changes a `+` in an embedded framework bundle identifier to `p` under the built app's Frameworks directory. The returned log records `com.firebase.Firebase-gRPC-C++` becoming `com.firebase.Firebase-gRPC-Cpp`. It edits build output, not Firebase SDK source, and is preserved in the generator. This passed the supplied unsigned simulator build; physical-device signing was not tested. The shared Package.resolved retains the exact transitive dependency revisions used by Khalid. Older Xcode compatibility with these resolved revisions has not been retested.
