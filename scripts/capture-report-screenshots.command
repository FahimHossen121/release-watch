#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p Report/screenshots
echo 'Additional native Firebase verification: run Release Watch in an iOS Simulator.'
echo 'Sign in with a Firebase account. Local Demo does not establish cloud operation.'
echo 'The six returned screenshots are preserved; these captures use separate names.'
names=(07-cloud-watchlist 08-cloud-release-details 09-validation)
instructions=(
  'Show the Firebase account watchlist after adding repositories with live GitHub lookup.'
  'Show a release after changing its read state, signing out and back in, and confirming the saved state.'
  'Try adding a duplicate repository and show the actual validation error.'
)
for index in 0 1 2; do
  echo "${instructions[$index]}"
  read -r -p 'Press Enter when the simulator shows that screen. ' unused
  xcrun simctl io booted screenshot "Report/screenshots/${names[$index]}.png"
done
echo 'Open your own Firestore console and show a record created by the running app.'
echo 'Hide unrelated identifiers. Select the relevant region after pressing Enter.'
read -r -p 'Press Enter to capture the Firestore evidence. ' unused
screencapture -i Report/screenshots/10-firestore.png
echo 'Return these images with the app check results. Captures alone do not certify every check.'
