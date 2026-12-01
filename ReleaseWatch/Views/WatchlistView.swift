import SwiftUI

@MainActor
struct WatchlistView: View {
    @EnvironmentObject private var auth: AuthViewModel
    @ObservedObject var model: WatchlistViewModel
    var openAdded: (String) -> Void
    @State private var unreadOnly = false
    @State private var newestFirst = false
    @State private var showingAdd = false
    @State private var editing: WatchEntry?
    @State private var deleting: WatchEntry?
    @State private var showAccount = false

    private var visibleEntries: [WatchEntry] {
        let filtered = model.entries.filter { entry in
            !unreadOnly || entry.isUnread(latestID: model.releases[entry.id]?.release.id)
        }
        return filtered.sorted { left, right in
            if newestFirst {
                let leftDate = model.releases[left.id]?.release.publishedDate ?? .distantPast
                let rightDate = model.releases[right.id]?.release.publishedDate ?? .distantPast
                if leftDate != rightDate { return leftDate > rightDate }
            }
            return left.title.localizedCaseInsensitiveCompare(right.title) == .orderedAscending
        }
    }

    var body: some View {
        List {
            if model.localMode {
                Section {
                    NoticeView(text: "Local Demo · Saved only on this device", icon: "externaldrive")
                    Toggle("Offline Samples", isOn: Binding(
                        get: { model.useSamples },
                        set: { value in Task { await model.changeSampleMode(value) } }
                    ))
                    .disabled(model.isRefreshing || model.isBusy)
                    Text(model.useSamples ? "Bundled release snapshots, not current GitHub data." : "Live GitHub requests. Firebase is not used in Local Demo.")
                        .font(.caption).foregroundColor(.secondary)
                }
            }

            Section {
                Toggle("Unread only", isOn: $unreadOnly)
                Picker("Sort", selection: $newestFirst) {
                    Text("Name").tag(false)
                    Text("Latest release").tag(true)
                }
            }

            if let message = model.errorMessage {
                Section {
                    NoticeView(text: message, icon: "exclamationmark.circle", warning: true)
                    Button("Dismiss Message") { model.errorMessage = nil }
                }
            }

            if let message = auth.errorMessage {
                Section {
                    NoticeView(text: message, icon: "exclamationmark.circle", warning: true)
                    Button("Dismiss Account Message") { auth.errorMessage = nil }
                }
            }

            Section {
                if model.isLoading {
                    HStack { ProgressView(); Text("Loading watchlist…") }
                } else if model.entries.isEmpty {
                    emptyWatchlist
                } else if visibleEntries.isEmpty {
                    VStack(alignment: .leading, spacing: 8) {
                        Text("No unread releases").font(.headline)
                        Text("Turn off the filter to see all followed repositories. A failed lookup isn't counted as unread.")
                            .font(.subheadline).foregroundColor(.secondary)
                    }.padding(.vertical, 12)
                } else {
                    ForEach(visibleEntries) { entry in
                        NavigationLink(value: entry.id) {
                            RepositoryRow(entry: entry, cached: model.releases[entry.id], failure: model.failures[entry.id])
                        }
                        .swipeActions(edge: .trailing, allowsFullSwipe: false) {
                            Button("Remove", role: .destructive) { deleting = entry }
                            Button("Rename") { editing = entry }.tint(.indigo)
                        }
                        .contextMenu {
                            Button { editing = entry } label: { Label("Rename", systemImage: "pencil") }
                            Button(role: .destructive) { deleting = entry } label: { Label("Remove", systemImage: "trash") }
                        }
                    }
                }
            } header: {
                Text("\(model.entries.count) followed · Latest stable releases")
            } footer: {
                Text("Refresh manually. GitHub's request allowance may be shared by the lab network.")
            }
        }
        .navigationTitle("Watchlist")
        .refreshable { await model.refresh() }
        .toolbar {
            ToolbarItem(placement: .navigationBarLeading) {
                Button { showAccount = true } label: { Image(systemName: "person.crop.circle") }
                    .accessibilityLabel("Account")
            }
            ToolbarItemGroup(placement: .navigationBarTrailing) {
                if model.isRefreshing { ProgressView() }
                else {
                    Button { Task { await model.refresh() } } label: { Image(systemName: "arrow.clockwise") }
                        .accessibilityLabel("Refresh releases")
                        .disabled(model.isLoading || model.isBusy)
                }
                Button { showingAdd = true } label: { Image(systemName: "plus") }
                    .accessibilityLabel("Add repository")
                    .disabled(model.isBusy || model.isLoading || model.isRefreshing || model.entries.count >= 10)
            }
        }
        .sheet(isPresented: $showingAdd) {
            RepositoryFormView(model: model, entry: nil) { id in
                showingAdd = false
                openAdded(id)
            }
        }
        .sheet(item: $editing) { entry in
            RepositoryFormView(model: model, entry: entry) { _ in editing = nil }
        }
        .confirmationDialog("Remove this repository?", isPresented: Binding(
            get: { deleting != nil }, set: { if !$0 { deleting = nil } }
        ), titleVisibility: .visible, presenting: deleting) { entry in
            Button("Remove from Watchlist", role: .destructive) {
                Task {
                    do { try await model.remove(id: entry.id) }
                    catch { model.errorMessage = error.localizedDescription }
                }
                deleting = nil
            }
        }
        .confirmationDialog("Account", isPresented: $showAccount, titleVisibility: .visible) {
            Button(auth.isDemo ? "Leave Local Demo" : "Sign Out", role: .destructive) { auth.signOut() }
        } message: {
            Text(auth.isDemo ? "Your demo watchlist remains on this device." : auth.email)
        }
    }

    private var emptyWatchlist: some View {
        VStack(alignment: .leading, spacing: 12) {
            Image(systemName: "tag").font(.largeTitle).foregroundColor(.indigo)
            Text("Follow your first release").font(.headline)
            Text("Add a public repository with a published stable release. You can follow up to 10.")
                .foregroundColor(.secondary)
            Button("Add Repository") { showingAdd = true }.buttonStyle(.borderedProminent)
            Text("Try obsidianmd/obsidian-releases, realm/SwiftLint, or rxhanson/Rectangle.")
                .font(.footnote).foregroundColor(.secondary)
        }.padding(.vertical, 16)
    }
}

struct RepositoryRow: View {
    let entry: WatchEntry
    let cached: CachedRelease?
    let failure: String?

    var body: some View {
        HStack(spacing: 12) {
            Image(systemName: "tag")
                .font(.title3).foregroundColor(.indigo)
                .frame(width: 40, height: 40)
                .background(Color.indigo.opacity(0.08)).cornerRadius(10)
            VStack(alignment: .leading, spacing: 4) {
                Text(entry.title).font(.headline)
                if entry.title != entry.repository {
                    Text(entry.repository).font(.caption).foregroundColor(.secondary)
                }
                if let cached = cached {
                    Text(cached.release.tagName).font(.subheadline).foregroundColor(.secondary)
                    Text(cached.isSample ? "Sample snapshot" : "Fetched \(cached.fetchedAt.formatted(date: .omitted, time: .shortened))")
                        .font(.caption2).foregroundColor(.secondary)
                } else {
                    Text(failure == nil ? "Waiting for release data" : "Release unavailable")
                        .font(.subheadline).foregroundColor(.secondary)
                }
                if let failure = failure {
                    Text(failure).font(.caption).foregroundColor(.orange).lineLimit(2)
                }
            }
            Spacer(minLength: 4)
            if entry.isUnread(latestID: cached?.release.id) {
                Circle().fill(Color.indigo).frame(width: 9, height: 9)
                    .accessibilityLabel("Unread release")
            }
        }
        .padding(.vertical, 6)
    }
}
