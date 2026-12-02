// swift-tools-version: 5.7
import PackageDescription

let package = Package(
    name: "ReleaseWatchCore",
    platforms: [.macOS(.v12), .iOS(.v16)],
    products: [.library(name: "ReleaseWatchCore", targets: ["ReleaseWatchCore"])],
    targets: [
        .target(name: "ReleaseWatchCore", path: "ReleaseWatch/Core"),
        .testTarget(name: "ReleaseWatchCoreTests", dependencies: ["ReleaseWatchCore"], path: "Tests")
    ]
)
