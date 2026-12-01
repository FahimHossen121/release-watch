import XCTest
@testable import ReleaseWatchCore

final class CoreTests: XCTestCase {
    func testRefreshGateQueuesSnapshotDuringAnActiveRequest() {
        var gate = RefreshGate()
        XCTAssertTrue(gate.begin())
        XCTAssertFalse(gate.begin())
        XCTAssertFalse(gate.begin())
        XCTAssertTrue(gate.end()) // Multiple snapshots need only one extra pass.
        XCTAssertTrue(gate.begin())
        XCTAssertFalse(gate.end())
    }
    func testRepositoryNormalizesURLsAndCase() throws {
        XCTAssertEqual(try RepositoryID(" ObsidianMD/Obsidian-Releases ").fullName, "obsidianmd/obsidian-releases")
        XCTAssertEqual(try RepositoryID("https://github.com/apple/swift.git").fullName, "apple/swift")
        XCTAssertEqual(try RepositoryID("https://github.com/apple/swift/").documentID, "apple~swift")
    }

    func testRejectsNonRepositoriesAndUnsafePaths() {
        for input in ["", "apple", "a/b/c", "a/..", "../b", "a/a b", "https://evil.example/a/b", "http://github.com/a/b", "https://github.com/a/b?x=y", "https://github.com/a/b/issues", "a/%2f", "-owner/repo"] {
            XCTAssertThrowsError(try RepositoryID(input), input)
        }
    }

    func testDecodeOptionalNotesAndISODate() throws {
        let data = Data(#"{"id":42,"tag_name":"v2.0","name":null,"body":null,"published_at":"2026-11-12T15:43:18Z","html_url":"https://github.com/a/b/releases/tag/v2.0"}"#.utf8)
        let release = try GitHubCodec.release(from: data, status: 200, headers: [:])
        XCTAssertEqual(release.id, 42)
        XCTAssertEqual(release.title, "v2.0")
        XCTAssertEqual(release.notes, "No release notes were provided.")
        XCTAssertNotNil(release.publishedDate)
    }

    func testHTTPFailuresAreDistinctAndDoNotDecodeSuccess() {
        XCTAssertThrowsError(try GitHubCodec.release(from: Data(), status: 404, headers: [:])) { error in
            XCTAssertEqual(error as? GitHubError, .notFound)
        }
        XCTAssertThrowsError(try GitHubCodec.release(from: Data(), status: 403, headers: ["x-ratelimit-remaining":"0", "x-ratelimit-reset":"1800000000"])) { error in
            XCTAssertEqual(error as? GitHubError, .rateLimited(reset: 1800000000))
        }
        XCTAssertThrowsError(try GitHubCodec.release(from: Data(), status: 403, headers: [:])) { error in
            XCTAssertEqual(error as? GitHubError, .http(403))
        }
        XCTAssertThrowsError(try GitHubCodec.release(from: Data("broken".utf8), status: 200, headers: [:]))
    }

    func testMissingTitleBodyAndDateDoNotInventMetadata() throws {
        let data = Data(#"{"id":8,"tag_name":"v1","html_url":"https://github.com/a/b/releases/tag/v1"}"#.utf8)
        let release = try GitHubCodec.release(from: data, status: 200, headers: [:])
        XCTAssertNil(release.publishedDate)
        XCTAssertEqual(release.title, "v1")
    }

    func testReadStateComparesIDsNotVersionStrings() throws {
        var entry = WatchEntry(repository: try RepositoryID("a/b"), displayName: "My Tool")
        XCTAssertFalse(entry.isUnread(latestID: nil))
        XCTAssertTrue(entry.isUnread(latestID: 12))
        entry.lastReadReleaseID = 12
        XCTAssertFalse(entry.isUnread(latestID: 12))
        XCTAssertTrue(entry.isUnread(latestID: 13))
        let roundTrip = try JSONDecoder().decode(WatchEntry.self, from: JSONEncoder().encode(entry))
        XCTAssertEqual(roundTrip, entry)
    }

    func testLocalStorePersistsCRUDAndDuplicateProtection() throws {
        let url = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString + ".json")
        defer { try? FileManager.default.removeItem(at: url) }
        let store = LocalWatchStore(url: url)
        var item = WatchEntry(repository: try RepositoryID("Apple/Swift"), displayName: "Swift")
        try store.upsert(item)
        XCTAssertEqual(try LocalWatchStore(url: url).load().count, 1)
        item.displayName = "Swift language"
        item.lastReadReleaseID = 99
        try store.upsert(item)
        XCTAssertEqual(try store.load(), [item])
        try store.delete(id: item.id)
        XCTAssertTrue(try store.load().isEmpty)
    }

    func testBadLocalDataSurfacesInsteadOfSilentlyOverwriting() throws {
        let url = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        defer { try? FileManager.default.removeItem(at: url) }
        try Data("corrupt".utf8).write(to: url)
        XCTAssertThrowsError(try LocalWatchStore(url: url).load())
    }
}
