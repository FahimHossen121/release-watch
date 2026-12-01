import SwiftUI

@MainActor
struct RepositoryFormView: View {
    @Environment(\.dismiss) private var dismiss
    @ObservedObject var model: WatchlistViewModel
    let entry: WatchEntry?
    var saved: (String) -> Void
    @State private var repository: String
    @State private var displayName: String
    @State private var errorMessage: String?
    @State private var saving = false

    init(model: WatchlistViewModel, entry: WatchEntry?, saved: @escaping (String) -> Void) {
        self.model = model
        self.entry = entry
        self.saved = saved
        _repository = State(initialValue: entry?.repository ?? "")
        _displayName = State(initialValue: entry?.displayName ?? "")
    }

    private var valid: Bool {
        (try? RepositoryID(repository)) != nil && displayName.count <= 80
    }

    var body: some View {
        NavigationStack {
            Form {
                Section {
                    RepositoryInput(text: $repository)
                        .disabled(entry != nil || saving)
                } header: { Text("Public GitHub Repository") }
                footer: { Text("Enter owner/repository or its https://github.com link. A published stable release is required.") }

                Section("Display Name (optional)") {
                    TextField("e.g. Obsidian", text: $displayName)
                        .disabled(saving)
                    Text("\(displayName.count)/80 characters")
                        .font(.caption).foregroundColor(displayName.count > 80 ? .red : .secondary)
                }
                if let errorMessage = errorMessage {
                    Section { NoticeView(text: errorMessage, icon: "exclamationmark.circle", warning: true) }
                }
                if entry == nil {
                    Section("Example Repositories") {
                        ForEach(["obsidianmd/obsidian-releases", "realm/SwiftLint", "rxhanson/Rectangle"], id: \.self) { name in
                            Button(name) { repository = name }.disabled(saving)
                        }
                    }
                }
            }
            .navigationTitle(entry == nil ? "Add Repository" : "Rename Repository")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Cancel") { dismiss() }.disabled(saving)
                }
                ToolbarItem(placement: .confirmationAction) {
                    if saving { ProgressView() }
                    else { Button("Save") { Task { await save() } }.disabled(!valid || model.isBusy) }
                }
            }
            .interactiveDismissDisabled(saving)
        }
    }

    private func save() async {
        saving = true
        errorMessage = nil
        defer { saving = false }
        do {
            let id: String
            if let entry = entry {
                try await model.rename(id: entry.id, displayName: displayName)
                id = entry.id
            } else {
                id = try await model.add(repository: repository, displayName: displayName)
            }
            saved(id)
        } catch { errorMessage = error.localizedDescription }
    }
}

struct RepositoryInput: View {
    // A binding edits the form's own state, rather than keeping a second copy.
    @Binding var text: String

    var body: some View {
        TextField("owner/repository", text: $text)
            .textInputAutocapitalization(.never)
            .autocorrectionDisabled()
            .keyboardType(.URL)
            .accessibilityLabel("Repository name or GitHub link")
    }
}
