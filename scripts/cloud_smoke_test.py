"""Verify the real Firebase backend using temporary accounts; never print credentials.

Run after enabling Email/Password and publishing Firebase/firestore.rules.
This is a backend test, not an iOS application or UI test.
"""
from pathlib import Path
import json
import plistlib
import secrets
import time
import urllib.request
import urllib.error
import uuid

ROOT = Path(__file__).resolve().parents[1]
CONFIG = plistlib.loads((ROOT / "ReleaseWatch/GoogleService-Info.plist").read_bytes())
KEY, PROJECT = CONFIG["API_KEY"], CONFIG["PROJECT_ID"]
AUTH = "https://identitytoolkit.googleapis.com/v1/accounts:"
BASE = f"https://firestore.googleapis.com/v1/projects/{PROJECT}/databases/(default)/documents"

def request(url, method="GET", data=None, token=None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request(url, json.dumps(data).encode() if data is not None else None, headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=25) as response:
            payload = response.read()
            return response.status, json.loads(payload) if payload else {}
    except urllib.error.HTTPError as error:
        return error.code, {}  # Do not echo potentially sensitive server data.

def run():
    users, results, paths = [], [], []
    try:
        for _ in range(2):
            password = secrets.token_urlsafe(24)
            status, user = request(AUTH + "signUp?key=" + KEY, "POST", {
                "email": "releasewatch-smoke-" + uuid.uuid4().hex + "@example.com",
                "password": password, "returnSecureToken": True,
            })
            assert status == 200, f"Temporary email sign-up failed ({status})."
            users.append(user)
            status, _ = request(AUTH + "signInWithPassword?key=" + KEY, "POST", {
                "email": user["email"], "password": password, "returnSecureToken": True,
            })
            assert status == 200, f"Password sign-in failed ({status})."
        results.append("Email sign-up and password sign-in: PASS")
        a, b = users
        path = BASE + "/users/" + a["localId"] + "/watchlist/obsidianmd~obsidian-releases"
        paths.append((path, a["idToken"]))
        fields = {
            "id": {"stringValue": "obsidianmd~obsidian-releases"},
            "repository": {"stringValue": "obsidianmd/obsidian-releases"},
            "displayName": {"stringValue": "Obsidian"},
            "createdAt": {"doubleValue": time.time()},
        }
        status, _ = request(path, "PATCH", {"fields": fields}, a["idToken"])
        assert status == 200, f"Create failed ({status})."
        status, doc = request(path, token=a["idToken"])
        assert status == 200 and doc["fields"]["displayName"]["stringValue"] == "Obsidian"
        fields["displayName"] = {"stringValue": "My Editor"}
        fields["lastReadReleaseID"] = {"integerValue": "42"}
        status, _ = request(path, "PATCH", {"fields": fields}, a["idToken"])
        assert status == 200, f"Rename/read-state update failed ({status})."
        status, doc = request(path, token=a["idToken"])
        assert status == 200 and doc["fields"]["lastReadReleaseID"]["integerValue"] == "42"
        results.append("Firestore create/read/rename/read-state: PASS")
        for token in (None, b["idToken"]):
            status, _ = request(path, token=token)
            assert status in (401, 403), f"Cross-account/unauthenticated read allowed ({status})."
        status, _ = request(path, "PATCH", {"fields": fields}, b["idToken"])
        assert status in (401, 403), "Cross-account write allowed."
        results.append("Unauthenticated and cross-account access denied: PASS")
        fields["displayName"] = {"stringValue": "x" * 81}
        status, _ = request(path, "PATCH", {"fields": fields}, a["idToken"])
        assert status == 403, f"Oversized display name accepted ({status})."
        results.append("Document validation rejects oversized display name: PASS")
        status, _ = request(path, "DELETE", token=a["idToken"])
        assert status == 200, f"Delete failed ({status})."
        status, _ = request(path, token=a["idToken"])
        assert status == 404
        results.append("Firestore delete: PASS")
    finally:
        for path, token in paths:
            request(path, "DELETE", token=token)
        for user in users:
            status, _ = request(AUTH + "delete?key=" + KEY, "POST", {"idToken": user["idToken"]})
            if status != 200:
                raise RuntimeError("Temporary account cleanup needs attention; no credentials printed.")
    results.append("Temporary test accounts and records cleaned up: PASS")
    report = {"project": PROJECT, "date": time.strftime("%Y-%m-%d"), "checks": results,
              "boundary": "REST backend only. Xcode/iOS runtime and screenshots not verified."}
    (ROOT / "docs/cloud-smoke-results.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("\n".join(results))

if __name__ == "__main__":
    run()
