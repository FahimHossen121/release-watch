#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p Report/screenshots
echo 'Run Release Watch in an iOS Simulator first. Capture actual app screens only.'
echo 'These captures do not automatically certify Firebase or Xcode testing.'
names=(01-sign-in 02-watchlist 03-add-edit 04-release-details 06-validation)
instructions=(
  'Show the sign-in screen (no password visible).'
  'Sign in with your own Firebase account and show 2-3 actual followed repositories.'
  'Show the Add Repository form with a valid owner/repository.'
  'Save/open a repository and show its release notes, date, and live fetched label.'
  'Try adding the same repository again and show the duplicate validation error.'
)
for index in 0 1 2 3 4; do
  echo "${instructions[$index]}"
  read -r -p 'Press Enter when the simulator shows that screen. ' unused
  xcrun simctl io booted screenshot "Report/screenshots/${names[$index]}.png"
done
echo 'Open your own Firestore console and show a watchlist record created by the running app.'
echo 'Avoid showing irrelevant account identifiers. Select that region after pressing Enter.'
read -r -p 'Press Enter to capture the Firestore evidence. ' unused
screencapture -i Report/screenshots/05-firestore.png
echo 'Saved screenshots. Review Report/screenshots/README.md and update Report/evidence.json only after completing the documented checks.'
