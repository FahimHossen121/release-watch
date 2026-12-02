"""Package the reviewed Git file list plus the local Firebase client plist.

Run after staging the delivery files. Never includes VM/reference/cache files.
The ZIP is a private handoff, not a GitHub artifact.
"""
from pathlib import Path
import hashlib
import plistlib
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT.parent / "ReleaseWatch_2207007_delivery.zip"
CONFIG = Path("ReleaseWatch/GoogleService-Info.plist")
config = plistlib.loads((ROOT / CONFIG).read_bytes())
assert config["BUNDLE_ID"] == "com.student.ReleaseWatch"
assert config["PROJECT_ID"] == "release-watch-2bc80"
tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode().split("\0")
files = [Path(name) for name in tracked if name] + [CONFIG]
files += [p.relative_to(ROOT) for p in (ROOT / "docs/build-logs").glob("*.log")]
assert Path("ReleaseWatch.xcodeproj/project.pbxproj") in files
assert Path("docs/KHALID_HANDOFF.md") in files
assert not any(p.parts[0] in {"VM", ".git", "BrowserPreview"} for p in files)
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as archive:
    for relative in sorted(set(files)):
        entry = zipfile.ZipInfo.from_file(ROOT / relative, "ReleaseWatch/" + relative.as_posix())
        entry.compress_type = zipfile.ZIP_DEFLATED
        if relative.suffix == ".command":
            entry.create_system = 3
            entry.external_attr = 0o100755 << 16
        archive.writestr(entry, (ROOT / relative).read_bytes())
with zipfile.ZipFile(OUT) as archive:
    for relative in set(files):
        assert archive.read("ReleaseWatch/" + relative.as_posix()) == (ROOT / relative).read_bytes()
print(f"Private handoff: {OUT}")
print(f"Files: {len(set(files))}; includes own Firebase plist; archive entries verified")
print("SHA256:", hashlib.sha256(OUT.read_bytes()).hexdigest())
