import Foundation
import Combine
import FirebaseFirestore

@MainActor
final class WatchlistViewModel: ObservableObject {
    @Published private(set) var entries: [WatchEntry] = []
    @Published private(set) var releases: [String: CachedRelease] = [:]
    @Published private(set) var failures: [String: String] = [:]
    @Published var errorMessage: String?
    @Published private(set) var isRefreshing = false
    @Published private(set) var isBusy = false
    @Published private(set) var isLoading = false
    @Published private(set) var useSamples = false
    private(set) var localMode = false
    private var uid: String?
    private var generation = UUID()
    private var listener: ListenerRegistration?
    private var refreshTask: Task<Void, Never>?
    private let service: ReleaseFetching
    private let localStore: LocalWatchStore
    private var lastAttempt: [String: Date] = [:]
    private var samples: [String: GitHubRelease] = [:]
    private var refreshGate = RefreshGate()
    static let maxEntries = 10

    init(service: ReleaseFetching = GitHubService()) {
        self.service = service
        let folder = FileManager.default.urls(for: .documentDirectory, in: .userDomainMask).first
            ?? FileManager.default.temporaryDirectory
        localStore = LocalWatchStore(url: folder.appendingPathComponent("releasewatch-demo.json"))
        if let url = Bundle.main.url(forResource: "sample-releases", withExtension: "json"),
           let data = try? Data(contentsOf: url),
           let decoded = try? JSONDecoder().decode([String: GitHubRelease].self, from: data) { samples = decoded }
    }

    func connect(sessionID: String?, demo: Bool) {
        if uid == sessionID && localMode == demo { return }
        listener?.remove(); listener = nil
        refreshTask?.cancel(); refreshTask = nil
        generation = UUID(); uid = sessionID; localMode = demo; useSamples = false
        refreshGate = RefreshGate()
        entries = []; releases = [:]; failures = [:]; lastAttempt = [:]
        errorMessage = nil; isBusy = false; isRefreshing = false; isLoading = false
        guard let sessionID = sessionID else { return }
        if demo {
            do { entries = try localStore.load() }
            catch { errorMessage = "Could not read local demo data: \(error.localizedDescription)" }
            startRefresh()
        } else {
            guard FirebaseSetup.configured else { errorMessage = FirebaseSetup.message; return }
            isLoading = true
            let token = generation
            listener = Firestore.firestore().collection("users").document(sessionID).collection("watchlist")
                .addSnapshotListener { [weak self] snapshot, error in
                    Task { @MainActor in
                        guard let self = self, self.generation == token else { return }
                        self.isLoading = false
                        if let error = error { self.errorMessage = error.localizedDescription; return }
                        do {
                            self.entries = try (snapshot?.documents ?? []).map { doc in
                                let data = try JSONSerialization.data(withJSONObject: doc.data())
                                let entry = try JSONDecoder().decode(WatchEntry.self, from: data)
                                let repo = try RepositoryID(entry.repository)
                                guard repo.documentID == entry.id, entry.id == doc.documentID else { throw GitHubError.invalidResponse }
                                return entry
                            }
                            let ids = Set(self.entries.map(\.id))
                            self.releases = self.releases.filter { ids.contains($0.key) }
                            self.failures = self.failures.filter { ids.contains($0.key) }
                            self.startRefresh()
                        } catch { self.errorMessage = "A saved entry could not be read: \(error.localizedDescription)" }
                    }
                }
        }
    }

    private func startRefresh() {
        refreshTask = Task { await refresh(force: false) }
    }

    func changeSampleMode(_ enabled: Bool) async {
        guard localMode, !isBusy else { return }
        refreshTask?.cancel()
        // A new epoch invalidates in-flight results from the previous source.
        generation = UUID(); useSamples = enabled
        refreshGate = RefreshGate()
        releases = [:]; failures = [:]; lastAttempt = [:]; isRefreshing = false
        await refresh(force: true)
    }

    func refresh(force: Bool = true) async {
        guard uid != nil, refreshGate.begin() else { return }
        let token = generation
        isRefreshing = true
        defer {
            if generation == token {
                isRefreshing = false
                if refreshGate.end() { startRefresh() }
            }
        }
        for entry in entries {
            guard generation == token, !Task.isCancelled else { return }
            // Non-forced collection updates do not refetch known results or recent failures.
            if !force, let attempt = lastAttempt[entry.id], Date().timeIntervalSince(attempt) < 60 { continue }
            lastAttempt[entry.id] = Date()
            do {
                let release = try await fetch(try RepositoryID(entry.repository))
                guard generation == token, !Task.isCancelled, entries.contains(where: { $0.id == entry.id }) else { return }
                releases[entry.id] = CachedRelease(release: release, isSample: useSamples)
                failures.removeValue(forKey: entry.id)
            } catch {
                guard generation == token, !Task.isCancelled else { return }
                failures[entry.id] = error.localizedDescription
                // Keep a previous successful response visible, explicitly paired with this error.
                if let gh = error as? GitHubError, case .rateLimited = gh { break }
            }
        }
    }

    private func fetch(_ repository: RepositoryID) async throws -> GitHubRelease {
        if useSamples {
            guard let release = samples[repository.fullName] else { throw GitHubError.noSample }
            return release
        }
        return try await service.latest(for: repository)
    }

    func add(repository input: String, displayName: String) async throws -> String {
        guard !isBusy, uid != nil else { throw operationError("Wait for the current operation to finish.") }
        guard entries.count < Self.maxEntries else { throw operationError("Keep at most 10 repositories for this mini project.") }
        let repo = try RepositoryID(input)
        guard !entries.contains(where: { $0.id == repo.documentID }) else { throw operationError("This repository is already in your watchlist.") }
        let name = try validName(displayName)
        let token = generation
        isBusy = true
        defer { if token == generation { isBusy = false } }
        // Validate that this public repository has a stable release before saving a follow.
        let release = try await fetch(repo)
        guard token == generation else { throw CancellationError() }
        let entry = WatchEntry(repository: repo, displayName: name)
        try await persist(entry)
        guard token == generation else { throw CancellationError() }
        replace(entry)
        releases[entry.id] = CachedRelease(release: release, isSample: useSamples)
        failures[entry.id] = nil; lastAttempt[entry.id] = Date()
        return entry.id
    }

    func rename(id: String, displayName: String) async throws {
        guard var entry = entries.first(where: { $0.id == id }) else { throw operationError("The entry no longer exists.") }
        entry.displayName = try validName(displayName)
        try await update(entry)
    }

    func setRead(id: String, releaseID: Int64?) async throws {
        guard var entry = entries.first(where: { $0.id == id }) else { throw operationError("The entry no longer exists.") }
        entry.lastReadReleaseID = releaseID
        try await update(entry)
    }

    private func update(_ entry: WatchEntry) async throws {
        guard !isBusy, uid != nil else { throw operationError("Wait for the current operation to finish.") }
        let token = generation; isBusy = true
        defer { if generation == token { isBusy = false } }
        try await persist(entry)
        guard generation == token else { throw CancellationError() }
        replace(entry)
    }

    func remove(id: String) async throws {
        guard !isBusy, let uid = uid else { throw operationError("Wait for the current operation to finish.") }
        let token = generation; isBusy = true
        defer { if generation == token { isBusy = false } }
        if localMode { try localStore.delete(id: id) }
        else { try await Firestore.firestore().collection("users").document(uid).collection("watchlist").document(id).delete() }
        guard generation == token else { throw CancellationError() }
        entries.removeAll { $0.id == id }; releases[id] = nil; failures[id] = nil
    }

    private func persist(_ entry: WatchEntry) async throws {
        guard let uid = uid else { throw CancellationError() }
        if localMode { try localStore.upsert(entry) }
        else {
            let data = try JSONSerialization.jsonObject(with: JSONEncoder().encode(entry)) as? [String: Any] ?? [:]
            try await Firestore.firestore().collection("users").document(uid).collection("watchlist").document(entry.id).setData(data)
        }
    }
    private func replace(_ entry: WatchEntry) {
        entries.removeAll { $0.id == entry.id }; entries.append(entry)
    }
    private func validName(_ input: String) throws -> String {
        let name = input.trimmingCharacters(in: .whitespacesAndNewlines)
        guard name.count <= 80 else { throw operationError("Keep the display name within 80 characters.") }
        return name
    }
    private func operationError(_ text: String) -> NSError {
        NSError(domain: "ReleaseWatch", code: 1, userInfo: [NSLocalizedDescriptionKey: text])
    }
}
