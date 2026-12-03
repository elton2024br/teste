#!/usr/bin/env python3
"""Synthetic tests for IPS creation/application; no commercial ROM is used."""

from pathlib import Path
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from build_ips import MAX_SIZE, apply, create  # noqa: E402


class BuildIpsTests(unittest.TestCase):
    def test_round_trip_separate_changes(self):
        source = bytes(range(64))
        target = bytearray(source)
        target[2:5] = b"ABC"
        target[40] = 0xFE
        patch = create(source, bytes(target))
        self.assertEqual(apply(source, patch), bytes(target))

    def test_change_at_reserved_eof_offset(self):
        eof_offset = 0x454F46
        source = bytes(eof_offset + 2)
        target = bytearray(source)
        target[eof_offset] = 1
        patch = create(source, bytes(target))
        self.assertEqual(apply(source, patch), bytes(target))

    def test_long_change_is_split_into_valid_records(self):
        source = bytes(70000)
        target = bytes([0xAA]) * len(source)
        patch = create(source, target)
        self.assertEqual(apply(source, patch), target)

    def test_rle_application(self):
        source = bytes(16)
        patch = b"PATCH" + (4).to_bytes(3, "big") + b"\0\0\0\5\x7f" + b"EOF"
        self.assertEqual(apply(source, patch), bytes(4) + b"\x7f" * 5 + bytes(7))

    def test_rejects_mismatched_sizes(self):
        with self.assertRaisesRegex(ValueError, "equal sizes"):
            create(b"a", b"ab")

    def test_rejects_oversized_input(self):
        oversized = bytes(MAX_SIZE + 1)
        with self.assertRaisesRegex(ValueError, "16 MiB"):
            create(oversized, oversized)

    def test_rejects_malformed_patch(self):
        with self.assertRaisesRegex(ValueError, "header"):
            apply(bytes(8), b"NOT IPS")
        with self.assertRaisesRegex(ValueError, "Truncated"):
            apply(bytes(8), b"PATCH\0")


if __name__ == "__main__":
    unittest.main()
