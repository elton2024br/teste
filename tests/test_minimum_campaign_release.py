#!/usr/bin/env python3
"""Tests that release-gate failures remain active under optimized Python."""

from pathlib import Path
import subprocess
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from check_minimum_campaign_release import (  # noqa: E402
    ReleaseCheckError,
    forbidden_tracked_files,
    require,
)


class MinimumCampaignReleaseTests(unittest.TestCase):
    def test_require_raises_release_error(self):
        with self.assertRaisesRegex(ReleaseCheckError, "blocked"):
            require(False, "blocked")

    def test_optimized_cli_rejects_non_rom(self):
        preview = ROOT / "docs/screenshots/intro/preview.png"
        result = subprocess.run(
            [
                sys.executable,
                "-O",
                str(ROOT / "tools/check_minimum_campaign_release.py"),
                "--rom",
                str(preview),
            ],
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Unexpected ROM size", result.stderr)

    def test_common_save_and_state_extensions_are_forbidden(self):
        candidates = [
            "player.sav", "player.srm", "player.dsv", "player.state",
            "player.sgm", "player.sa1", "player.ss0", "player.ss9",
            "docs/report.json",
        ]
        self.assertEqual(
            forbidden_tracked_files(candidates),
            sorted(candidates[:-1]),
        )


if __name__ == "__main__":
    unittest.main()
