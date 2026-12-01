import Foundation
#if canImport(FoundationNetworking)
import FoundationNetworking
#endif

public protocol ReleaseFetching {
    func latest(for repository: RepositoryID) async throws -> GitHubRelease
}

public final class GitHubService: ReleaseFetching {
    public static let baseURL = "https://api.github.com"
    public typealias Transport = (URLRequest) async throws -> (Data, Int, [String: String])
    private let transport: Transport
    public init(transport: @escaping Transport = GitHubService.liveTransport) { self.transport = transport }

    public func latest(for repository: RepositoryID) async throws -> GitHubRelease {
        guard let url = URL(string: Self.baseURL + "/repos/" + repository.fullName + "/releases/latest") else {
            throw GitHubError.invalidRepository
        }
        var request = URLRequest(url: url, cachePolicy: .reloadIgnoringLocalCacheData, timeoutInterval: 20)
        request.setValue("application/vnd.github+json", forHTTPHeaderField: "Accept")
        request.setValue("2022-11-28", forHTTPHeaderField: "X-GitHub-Api-Version")
        request.setValue("ReleaseWatch-Student-App", forHTTPHeaderField: "User-Agent")
        let (data, status, headers) = try await transport(request)
        return try GitHubCodec.release(from: data, status: status, headers: headers)
    }

    public static func liveTransport(_ request: URLRequest) async throws -> (Data, Int, [String: String]) {
        let (data, response) = try await URLSession.shared.data(for: request)
        guard let http = response as? HTTPURLResponse else { throw GitHubError.invalidResponse }
        var headers: [String: String] = [:]
        for (key, value) in http.allHeaderFields { headers[String(describing: key)] = String(describing: value) }
        return (data, http.statusCode, headers)
    }
}

public struct CachedRelease: Codable {
    public let release: GitHubRelease
    public let fetchedAt: Date
    public let isSample: Bool
    public init(release: GitHubRelease, fetchedAt: Date = Date(), isSample: Bool = false) {
        self.release = release; self.fetchedAt = fetchedAt; self.isSample = isSample
    }
}
