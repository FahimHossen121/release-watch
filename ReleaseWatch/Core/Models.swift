import Foundation

/// Canonical identity drives both deduplication and safe Firestore document paths.
public struct RepositoryID: Hashable {
    public let fullName: String
    public var documentID: String { fullName.replacingOccurrences(of: "/", with: "~") }
    public var shortName: String { String(fullName.split(separator: "/").last ?? "") }

    public init(_ input: String) throws {
        var name = input.trimmingCharacters(in: .whitespacesAndNewlines)
        if name.contains("://") {
            guard let url = URLComponents(string: name), url.scheme == "https",
                  url.host?.lowercased() == "github.com", url.query == nil, url.fragment == nil,
                  url.user == nil, url.password == nil, url.port == nil else { throw GitHubError.invalidRepository }
            name = String(url.path.dropFirst())
            if name.hasSuffix("/") { name.removeLast() }
        }
        if name.hasSuffix(".git") { name.removeLast(4) }
        let parts = name.split(separator: "/", omittingEmptySubsequences: false)
        guard parts.count == 2, name.count <= 140 else { throw GitHubError.invalidRepository }
        let owner = String(parts[0]), repo = String(parts[1])
        guard (1...39).contains(owner.count),
              owner.range(of: "^[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*$", options: .regularExpression) != nil,
              (1...100).contains(repo.count), ![".", ".."].contains(repo),
              repo.range(of: "^[A-Za-z0-9_.-]+$", options: .regularExpression) != nil else {
            throw GitHubError.invalidRepository
        }
        fullName = name.lowercased()
    }
}

public struct GitHubRelease: Codable, Equatable {
    public let id: Int64
    public let tagName: String
    public let name: String?
    public let body: String?
    public let publishedAt: String?
    public let htmlURL: String
    enum CodingKeys: String, CodingKey {
        case id, name, body
        case tagName = "tag_name", publishedAt = "published_at", htmlURL = "html_url"
    }
    public var title: String {
        if let name = name, !name.isEmpty { return name }
        return tagName
    }
    public var notes: String {
        if let body = body, !body.isEmpty { return body }
        return "No release notes were provided."
    }
    public var publishedDate: Date? { publishedAt.flatMap { ISO8601DateFormatter().date(from: $0) } }
    public var safeURL: URL? {
        guard let url = URL(string: htmlURL), url.scheme == "https", url.host == "github.com" else { return nil }
        return url
    }
}

public struct WatchEntry: Codable, Identifiable, Equatable {
    public var id: String
    public var repository: String
    public var displayName: String
    public var lastReadReleaseID: Int64?
    public var createdAt: Double
    public init(repository: RepositoryID, displayName: String = "") {
        id = repository.documentID
        self.repository = repository.fullName
        self.displayName = displayName.trimmingCharacters(in: .whitespacesAndNewlines)
        createdAt = Date().timeIntervalSince1970
    }
    public var title: String { displayName.isEmpty ? repository : displayName }
    public func isUnread(latestID: Int64?) -> Bool {
        guard let latestID = latestID else { return false }
        return lastReadReleaseID != latestID
    }
}

public enum GitHubError: LocalizedError, Equatable {
    case invalidRepository, notFound, rateLimited(reset: Double?), http(Int), invalidResponse, noSample
    public var errorDescription: String? {
        switch self {
        case .invalidRepository: return "Enter owner/repository or its public https://github.com link."
        case .notFound: return "No public stable release found. The repository may be private, missing, or have no published releases."
        case .rateLimited(let reset):
            if let reset = reset {
                return "GitHub's shared request limit was reached. Try after \(Date(timeIntervalSince1970: reset).formatted(date: .omitted, time: .shortened))."
            }
            return "GitHub is limiting requests. Wait before refreshing again."
        case .http(let status): return "GitHub returned HTTP \(status). Try again later."
        case .invalidResponse: return "The response could not be read as a GitHub release."
        case .noSample: return "No bundled sample for this repository. Turn off Offline Samples to use live GitHub."
        }
    }
}

public enum GitHubCodec {
    public static func release(from data: Data, status: Int, headers: [String: String]) throws -> GitHubRelease {
        let h = Dictionary(headers.map { ($0.key.lowercased(), $0.value) }, uniquingKeysWith: { _, new in new })
        switch status {
        case 200: break
        case 404: throw GitHubError.notFound
        case 429: throw GitHubError.rateLimited(reset: h["x-ratelimit-reset"].flatMap(Double.init))
        case 403 where h["x-ratelimit-remaining"] == "0" || h["retry-after"] != nil:
            throw GitHubError.rateLimited(reset: h["x-ratelimit-reset"].flatMap(Double.init))
        default: throw GitHubError.http(status)
        }
        do { return try JSONDecoder().decode(GitHubRelease.self, from: data) }
        catch { throw GitHubError.invalidResponse }
    }
}

/// Firestore may emit a cached snapshot and a server snapshot in quick succession.
/// Finish the current refresh, then run one queued pass instead of cancelling it.
public struct RefreshGate {
    private var active = false
    private var pending = false
    public init() {}
    public mutating func begin() -> Bool {
        if active { pending = true; return false }
        active = true
        return true
    }
    public mutating func end() -> Bool {
        active = false
        let needsAnotherPass = pending
        pending = false
        return needsAnotherPass
    }
}
