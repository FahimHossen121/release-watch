#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p docs/build-logs
swift test 2>&1 | tee docs/build-logs/swift-test.log
xcodebuild -resolvePackageDependencies -project ReleaseWatch.xcodeproj -scheme ReleaseWatch 2>&1 | tee docs/build-logs/package-resolution.log
xcodebuild -project ReleaseWatch.xcodeproj -scheme ReleaseWatch -destination 'generic/platform=iOS Simulator' -configuration Debug -derivedDataPath DerivedData CODE_SIGNING_ALLOWED=NO build 2>&1 | tee docs/build-logs/xcodebuild.log
echo 'Build completed. Open Xcode, choose the simulator, and run the app to check Firebase and capture the real screens.'
