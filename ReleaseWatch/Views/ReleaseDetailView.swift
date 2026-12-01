import SwiftUI

@MainActor
struct ReleaseDetailView: View {
    @ObservedObject var model: WatchlistViewModel
    let entryID: String
    @State private var errorMessage: String?

    private var entry: WatchEntry? { model.entries.first { $0.id == entryID } }

    var body: some View {
        ScrollView {
            if let entry = entry {
                VStack(alignment: .leading, spacing: 22) {
                    Text(entry.repository).font(.subheadline).foregroundColor(.secondary)
                    if let cached = model.releases[entryID] {
                        releaseContent(entry: entry, cached: cached)
                    } else {
                        NoticeView(text: model.failures[entryID] ?? "No release has been loaded yet.", icon: "exclamationmark.circle", warning: true)
                        Button("Retry Lookup") { Task { await model.refresh() } }
                            .buttonStyle(.borderedProminent).disabled(model.isRefreshing)
                    }
                }
                .padding(24)
                .frame(maxWidth: 680, alignment: .leading)
                .frame(maxWidth: .infinity)
            } else {
                Text("This repository is no longer in your watchlist.")
                    .foregroundColor(.secondary).padding(24)
            }
        }
        .navigationTitle(entry?.title ?? "Release")
        .navigationBarTitleDisplayMode(.inline)
    }

    private func releaseContent(entry: WatchEntry, cached: CachedRelease) -> some View {
        VStack(alignment: .leading, spacing: 22) {
            VStack(alignment: .leading, spacing: 10) {
                Text(cached.release.tagName).font(.largeTitle.bold()).textSelection(.enabled)
                if cached.release.title != cached.release.tagName {
                    Text(cached.release.title).font(.title3.bold())
                }
                if let date = cached.release.publishedDate {
                    Text("Published \(date.formatted(date: .abbreviated, time: .shortened))")
                        .font(.subheadline).foregroundColor(.secondary)
                } else {
                    Text("Publication date unavailable").font(.subheadline).foregroundColor(.secondary)
                }
                Text(entry.isUnread(latestID: cached.release.id) ? "Unread release" : "Marked as read")
                    .font(.caption.bold()).foregroundColor(.indigo)
                    .padding(.horizontal, 10).padding(.vertical, 6)
                    .background(Color.indigo.opacity(0.08)).cornerRadius(8)
            }
            NoticeView(text: cached.isSample ? "Sample snapshot · bundled data, not a live check" : "Fetched \(cached.fetchedAt.formatted(date: .abbreviated, time: .shortened)). Refresh the watchlist to check again.")
            if let failure = model.failures[entryID] {
                NoticeView(text: "The latest refresh failed: \(failure) Showing the previously fetched release.", icon: "exclamationmark.circle", warning: true)
            }
            Divider()
            Text("Release Notes").font(.title2.bold())
            // Plain text avoids executing/rendering arbitrary HTML from release authors.
            Text(cached.release.notes).font(.body).textSelection(.enabled)
                .frame(maxWidth: .infinity, alignment: .leading)
            Divider()
            if let errorMessage = errorMessage {
                NoticeView(text: errorMessage, icon: "exclamationmark.circle", warning: true)
            }
            Button {
                Task {
                    do {
                        errorMessage = nil
                        let releaseID = entry.isUnread(latestID: cached.release.id) ? cached.release.id : nil
                        try await model.setRead(id: entryID, releaseID: releaseID)
                    } catch { errorMessage = error.localizedDescription }
                }
            } label: {
                Label(entry.isUnread(latestID: cached.release.id) ? "Mark as Read" : "Mark as Unread", systemImage: "checkmark.circle")
                    .frame(maxWidth: .infinity).padding(.vertical, 6)
            }
            .buttonStyle(.borderedProminent).disabled(model.isBusy)
            if let url = cached.release.safeURL {
                Link("View on GitHub", destination: url)
                    .frame(maxWidth: .infinity).padding(.bottom, 12)
            }
        }
    }
}
