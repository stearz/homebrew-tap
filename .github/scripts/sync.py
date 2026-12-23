"""Synchronize static Homebrew URLs and checksums from public GitHub releases."""

from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tomllib
from tempfile import NamedTemporaryFile

ROOT = Path(__file__).resolve().parents[2]
VERSION = r"(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)"
DIGEST = r"[0-9a-f]{64}"


def version(value):
    return tuple(map(int, value.split(".")))


def update(package, before, release):
    tag = release["tag_name"]
    if release["draft"] or release["prerelease"] or not re.fullmatch("v" + VERSION, tag):
        return before, "Skipped non-stable tag"
    current, = re.findall(r'^  version "(' + VERSION + r')"$', before, re.M)
    latest = tag[1:]
    if version(latest) < version(current):
        return before, f"Kept newer local version {current}"

    hashes = {a["name"]: a.get("digest") or "" for a in release["assets"]
              if a["state"] == "uploaded"}
    missing = [name for name in package["assets"] + package.get("requires", [])
               if not re.fullmatch("sha256:" + DIGEST, hashes.get(name, ""))]
    if missing:
        msg = f"{tag} missing assets or SHA-256: {', '.join(missing)}"
        if datetime.now(timezone.utc) - datetime.fromisoformat(release["published_at"]) > timedelta(hours=2):
            raise ValueError(msg)
        return before, "Waiting for " + msg

    base = f'https://github.com/{package["repository"]}/releases/download/'
    after = before.replace(f'  version "{current}"', f'  version "{latest}"', 1)
    # Pair each digest with its URL. Casks put the digest before the URL.
    for name in package["assets"]:
        url = f'url "{base}v{current}/{name}"'
        checksum = f'sha256 "{hashes[name][7:]}"'
        new_url = f'url "{base}{tag}/{name}"'
        fields = [re.escape(url), f'sha256 "{DIGEST}"']
        values = [new_url, checksum]
        if package["path"].startswith("Casks/"):
            fields.reverse()
            values.reverse()
        pattern = r"^([ ]+)" + fields[0] + r"(\n+\1)" + fields[1] + "$"
        after, count = re.subn(pattern, lambda m: m[1] + values[0] + m[2] + values[1],
                               after, flags=re.M)
        if count != 1:
            raise ValueError(f"Expected one URL and checksum for {name}")
    if latest == current and after != before:
        raise ValueError(f"Checksum changed for {tag}. Review manually.")
    return after, f"{current} → {latest}" if after != before else f"Current ({current})"


def sync(package, dry_run):
    path = ROOT / package["path"]
    endpoint = f'repos/{package["repository"]}/releases/latest'
    release = json.loads(subprocess.check_output(["gh", "api", endpoint], timeout=60))
    before = path.read_text()
    after, status = update(package, before, release)
    if after != before:
        subprocess.run(["ruby", "-c"], input=after, text=True, check=True)
        if not dry_run:
            # A failed write must never leave a truncated file for the publish step.
            with NamedTemporaryFile("w", dir=path.parent, delete=False) as tmp:
                tmp.write(after)
            Path(tmp.name).chmod(0o644)
            Path(tmp.name).replace(path)
    return status


def main():
    packages = tomllib.loads((ROOT / "packages.toml").read_text())
    failed = False
    lines = []
    for name, package in packages.items():
        try:
            status = sync(package, "--dry-run" in sys.argv)
        except (ValueError, KeyError, TypeError, OSError, subprocess.SubprocessError) as error:
            failed = True
            status = f"Failed: {error}"
        lines.append(f"- **{name}** {status}")
        print(lines[-1])
    if summary := os.getenv("GITHUB_STEP_SUMMARY"):
        with open(summary, "a") as out:
            print(*lines, sep="\n", file=out)
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
