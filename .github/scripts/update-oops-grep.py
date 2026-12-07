"""Update the Homebrew formula from stable GitHub release metadata on stdin."""

import json
from pathlib import Path
import re
import sys

FORMULA = Path("Formula/oops-grep.rb")
RELEASE_URL = "https://github.com/stearz/oops-grep/releases/download/"
VERSION = r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)"
ARCHIVES = tuple(
    f"oops-grep-{platform}-{arch}.tar.gz"
    for platform in ("macos", "linux")
    for arch in ("amd64", "arm64")
)


def version_tuple(version):
    return tuple(map(int, version.split(".")))


def update_formula(formula, release):
    tag = release["tag_name"]
    if release["draft"] or release["prerelease"] or not re.fullmatch("v" + VERSION, tag):
        return formula, "No stable release to publish."

    version_pattern = re.compile(r'^  version "(' + VERSION + r')"$', re.MULTILINE)
    installed, = version_pattern.findall(formula)
    latest = tag[1:]
    if version_tuple(latest) <= version_tuple(installed):
        return formula, "The formula is already up to date."

    digests = {
        asset["name"]: asset.get("digest") or ""
        for asset in release["assets"]
        if asset["state"] == "uploaded"
    }
    updated = version_pattern.sub(f'  version "{latest}"', formula)
    for archive in ARCHIVES:
        digest = digests.get(archive, "")
        if not re.fullmatch(r"sha256:[a-f0-9]{64}", digest):
            return formula, f"Waiting for {archive} and its SHA-256 digest."

        old_url = f'{RELEASE_URL}v{installed}/{archive}'
        pattern = re.compile(
            r'(^\s+url ")' + re.escape(old_url) + r'("\n\s+sha256 ")[a-f0-9]{64}(")',
            re.MULTILINE,
        )
        new_url = f'{RELEASE_URL}{tag}/{archive}'
        updated, count = pattern.subn(
            lambda match: match[1] + new_url + match[2] + digest[7:] + match[3],
            updated,
        )
        if count != 1:
            raise ValueError(f"Expected exactly one formula entry for {archive}")

    return updated, f"Updated the formula to {tag}."


def main():
    before = FORMULA.read_text(encoding="utf-8")
    after, message = update_formula(before, json.load(sys.stdin))
    if after != before:
        FORMULA.write_text(after, encoding="utf-8")
    print(message)


if __name__ == "__main__":
    main()
