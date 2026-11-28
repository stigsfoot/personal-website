import importlib.util
import unittest
from pathlib import Path
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("hosting", Path(__file__).resolve().parents[1] / "scripts/firebase-release.py")
hosting = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hosting)


def release(key, version, message=""):
    return {"name": "sites/noblespage-f6bcc/channels/live/releases/" + key, "message": message,
            "version": {"name": "sites/noblespage-f6bcc/versions/" + version}}


class ExactReleaseTest(unittest.TestCase):
    def setUp(self):
        self.old = release("old-release", "old")
        self.preview = release("preview-release", "reviewed")
        self.live = self.old
        self.receipt = {"source": "a" * 40, "previous_release": self.old["name"], "previous_live": "old",
                        "version": "reviewed", "run_id": "321", "site": hosting.SITE, "channel": "manual-preview"}
        self.writes = []
        self.addCleanup(patch.stopall)
        patch.dict(hosting.os.environ, GITHUB_SHA=self.receipt["source"]).start()
        patch.object(hosting, "api", self.api).start()
        patch.object(hosting, "summary").start()

    def api(self, path, body=None):
        if path == "/channels/live":
            return {"release": self.live}
        if path == "/channels/manual-preview":
            return {"release": self.preview}
        self.assertIsNotNone(body)
        version = path.rsplit("%2F", 1)[-1]
        self.assertEqual(path, "/channels/live/releases?versionName=sites%2Fnoblespage-f6bcc%2Fversions%2F" + version)
        self.writes.append(version)
        self.live = release("release-" + str(len(self.writes)), version, body["message"])
        return self.live

    def apply(self, operation="publish", version="reviewed"):
        hosting.promote({"operation": operation, "version": version}, self.receipt)

    def test_read_only_preflight_and_exact_promotion_and_rollback(self):
        self.apply("check")
        self.assertEqual(self.writes, [])
        self.apply()
        self.apply()  # A retry after Firebase accepted the first write.
        self.apply("rollback", "old")
        self.assertEqual(self.writes, ["reviewed", "old"])
        with self.assertRaises(SystemExit):
            self.apply()  # An old approval cannot undo a rollback to the same version.

    def test_changed_release_of_same_live_version(self):
        self.live = release("intervening-release", "old")
        with self.assertRaises(SystemExit):
            self.apply()
        self.assertEqual(self.writes, [])

    def test_other_version_channel_or_commit(self):
        with self.assertRaises(SystemExit):
            self.apply(version="guessed")
        with patch.dict(hosting.os.environ, GITHUB_SHA="b" * 40), self.assertRaises(SystemExit):
            self.apply()
        self.preview = release("other", "moved")
        with self.assertRaises(SystemExit):
            self.apply()
        self.receipt["channel"] = "pr-42"
        with self.assertRaises(SystemExit):
            self.apply()
        self.assertEqual(self.writes, [])

    def test_rollback_refuses_unrelated_live_release(self):
        self.live = release("other", "reviewed", "a different deployment")
        with self.assertRaises(SystemExit):
            self.apply("rollback", "old")
        self.assertEqual(self.writes, [])
