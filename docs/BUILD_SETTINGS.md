# Xcode project settings

The generated project uses classic Xcode groups (object version 56), Swift 5 language mode, iOS 16.0 minimum, an iPhone portrait app and automatic signing without a preset team. Set your own team for a physical device. The shared ReleaseWatch scheme runs the app; portable core tests run separately with `swift test` from this project folder.

Firebase Core, Auth and Firestore are pinned to **exact 10.9.0**, matching the friend reference supplied by the student. `-ObjC` is linked. This is compatibility configuration, not proof of an Xcode build on the lab machine.

Add your own Firebase configuration at `ReleaseWatch/GoogleService-Info.plist`; its iOS bundle identifier must be `com.student.ReleaseWatch`. The final build phase copies this file into the bundle only when present. An absent plist does not break resource copying; the app offers explicit Local Demo. The file is not hard-coded as a required Xcode resource, so do not add another copy to Copy Bundle Resources. A previous built configuration is removed from the app product when the source plist is absent. No friend's configuration or account is copied.

Keychain Sharing is declared for the app's own bundle access group, as suggested by the lab setup sheet. There are no hard-coded team identifiers. Package resolution requires internet access on the Mac. No SDK-source edits from old setup workarounds are applied.

To regenerate after adding Swift files, run `python3 scripts/generate_project.py` on the Mac (or `python scripts/generate_project.py` on Windows). The script enumerates current source files and produces deterministic IDs. It does not edit Swift sources. The existing app icon and accent assets must remain in `ReleaseWatch/Resources/Assets.xcassets`. After regeneration, reopen `ReleaseWatch.xcodeproj`.
