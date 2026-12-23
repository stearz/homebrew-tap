from datetime import datetime, timezone
import tomllib
import unittest
from unittest.mock import patch

import sync

PACKAGES = tomllib.loads((sync.ROOT / "packages.toml").read_text())


def release(pkg):
    return dict(tag_name="v99.0.0", draft=False, prerelease=False,
                published_at=datetime.now(timezone.utc).isoformat(),
                assets=[dict(name=name, state="uploaded", digest=f"sha256:{i:064x}")
                        for i, name in enumerate(pkg["assets"] + pkg.get("requires", []), 1)])


class SyncTests(unittest.TestCase):
    def setUp(self):
        self.pkg = PACKAGES["darniri"]
        self.before = (sync.ROOT / self.pkg["path"]).read_text()
        self.data = release(self.pkg)

    def test_roundtrip(self):
        for pkg in PACKAGES.values():
            before = (sync.ROOT / pkg["path"]).read_text()
            data = release(pkg)
            after, _ = sync.update(pkg, before, data)
            self.assertIn('version "99.0.0"', after)
            for i, name in enumerate(pkg["assets"], 1):
                self.assertIn(f"/v99.0.0/{name}", after)
                self.assertIn(f'sha256 "{i:064x}"', after)
            self.assertEqual(sync.update(pkg, after, data)[0], after)
            data["assets"][0]["digest"] = "sha256:" + "a" * 64
            with self.assertRaisesRegex(ValueError, "Checksum changed"):
                sync.update(pkg, after, data)

    def test_skip(self):
        for change in [dict(draft=True), dict(prerelease=True), dict(tag_name="v0.0.1"),
                       dict(tag_name="v99.0.0-beta")]:
            self.assertEqual(sync.update(self.pkg, self.before, self.data | change)[0], self.before)

    def test_incomplete(self):
        for pkg in PACKAGES.values():
            data = release(pkg)
            before = (sync.ROOT / pkg["path"]).read_text()
            data["assets"][-1]["digest"] = None
            self.assertEqual(sync.update(pkg, before, data)[0], before)
            data["published_at"] = "2020-01-01T00:00:00Z"
            with self.assertRaisesRegex(ValueError, "missing assets"):
                sync.update(pkg, before, data)

    def test_invalid_layout(self):
        with self.assertRaises(ValueError):
            sync.update(self.pkg, self.before.replace("url ", "other "), self.data)

    @patch.dict("os.environ", {"GITHUB_STEP_SUMMARY": ""})
    @patch("sync.sync")
    def test_isolation(self, run):
        run.side_effect = [ValueError("broken")] + ["ok"] * (len(PACKAGES) - 1)
        with patch("builtins.print"):
            self.assertEqual(sync.main(), 1)
        self.assertEqual(run.call_count, len(PACKAGES))
