import XCTest
import Foundation
#if canImport(FoundationNetworking)
import FoundationNetworking
#endif
@testable import ReleaseWatchCore

final class ServiceTests: XCTestCase {
    func testRequestTargetsOnlyFixedGitHubHost() async throws {
        let service = GitHubService { request in
            XCTAssertEqual(request.url?.absoluteString, "https://api.github.com/repos/apple/swift/releases/latest")
            XCTAssertEqual(request.value(forHTTPHeaderField: "Accept"), "application/vnd.github+json")
            return (Data(#"{"id":2,"tag_name":"v1","html_url":"https://github.com/apple/swift/releases/tag/v1"}"#.utf8), 200, [:])
        }
        let result = try await service.latest(for: RepositoryID("apple/swift"))
        XCTAssertEqual(result.id, 2)
    }
    func testNetworkFailurePropagates() async {
        let service = GitHubService { _ in throw URLError(.notConnectedToInternet) }
        do {
            _ = try await service.latest(for: RepositoryID("a/b"))
            XCTFail("Offline request must not return fabricated data")
        } catch {
            XCTAssertEqual((error as? URLError)?.code, .notConnectedToInternet)
        }
    }
}
