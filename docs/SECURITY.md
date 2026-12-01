# Security and configuration

- `ReleaseWatch/GoogleService-Info.plist` is the app's Firebase client configuration. It is ignored by Git and belongs in the private handoff ZIP. Public-clone users need to receive it separately and put it at that exact path.
- The plist is client configuration, not a Firebase administrator credential. Firestore access is enforced by the published account-scoped rules. Do not loosen those rules to make a test pass.
- The iOS app has no `.env` setup and does not need a GitHub token. GitHub's public API is called without an app secret and can be rate-limited when the lab shares an IP address.
- Never put service-account private keys, administrator credentials, account passwords or recovery codes in the app, repository, screenshots, report or ZIP. Create a throwaway email/password account in the app for the Mac check.
- Screenshots should show only the account and Firestore details needed to demonstrate the app. Hide unrelated identifiers and never show a password.
