import Foundation

/// Local demo data has its own file. Cloud failures never fall back to this silently.
public final class LocalWatchStore {
    public let url: URL
    public init(url: URL) { self.url = url }
    public func load() throws -> [WatchEntry] {
        guard FileManager.default.fileExists(atPath: url.path) else { return [] }
        return try JSONDecoder().decode([WatchEntry].self, from: Data(contentsOf: url))
    }
    public func upsert(_ entry: WatchEntry) throws {
        var entries = try load()
        entries.removeAll { $0.id == entry.id }
        entries.append(entry)
        try save(entries)
    }
    public func delete(id: String) throws {
        try save(load().filter { $0.id != id })
    }
    private func save(_ entries: [WatchEntry]) throws {
        try FileManager.default.createDirectory(at: url.deletingLastPathComponent(), withIntermediateDirectories: true)
        try JSONEncoder().encode(entries).write(to: url, options: .atomic)
    }
}
