# Release Watch — demonstration and viva

## Five-minute demonstration

1. Open the actual app on the lab Mac/device before your turn. Firebase project `release-watch-2bc80` is configured and backend REST-tested, but the native build and Firebase SDK flow still need a Mac check. Confirm network access and use your own test account.
2. Sign in and add `obsidianmd/obsidian-releases`. Explain the `owner/repo` input and live JSON lookup.
3. Open the release details, compare the date/version with its GitHub link, and mark the displayed release as read. Toggle the unread filter.
4. Rename the followed project. Sign out and back in to show that Firestore remembers the list and read state. Remove the follow.
5. Try malformed input or a repository without a published release. Explain the error instead of substituting sample data silently.

If network access fails, clearly announce local/sample mode. Demonstrate its behavior but do not describe it as a successful cloud test. The 1 December notice requires a **printed report with relevant screenshots** for evaluation on **2 December 2026**; consult the latest group-specific schedule. Use real screenshots from the running build.

## Questions you should answer

- **What is new/unread?** A successfully fetched release ID differs from the last ID that this user marked as read. A missing release is unknown, not unread.
- **Why compare IDs?** Tags are arbitrary strings; string comparison does not reliably order versions.
- **What does Codable do?** It maps JSON fields into typed Swift values. Explain snake-case keys, absent dates/notes and non-success HTTP responses.
- **State versus binding?** State owns a value; a binding provides a read/write connection to someone else's value.
- **Who owns the models?** The owning view uses StateObject; receiving views use ObservedObject; the app shares session state through EnvironmentObject.
- **Why Firestore?** It persists account-specific follows and read IDs. GitHub is the external source of release information.
- **What protects accounts?** UID-scoped paths and server-side rules, not just hidden UI. Explain listener cleanup and stale request protection on sign-out.
- **How does caching work?** A timestamp describes the fetched result. Refresh errors do not make an older release current. Avoid automatic polling on the shared API allowance.

## Five short changes to practise

1. Add an oldest-release sort option alongside the existing name/latest-release sorting.
2. Change a validation message without changing repository acceptance rules.
3. Add a computed read/unread count above the list.
4. Add a copy-repository-name action in the detail view.
5. Change the existing display-name counter from characters used to characters remaining.

Trace each change from input to model to UI. Know the complete project, not just the screen you edited: the notice says teachers may ask for changes anywhere.
