#!/usr/bin/env python3
"""Audit the current minimum-campaign source build without distributing a ROM."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[1]
EXPECTED_ROM_SIZE = 16 * 1024 * 1024
ALLOWED_TRACKED_GBA = {
    "pokefirered/data/mb_berry_fix.gba",
    "pokefirered/data/mb_colosseum.gba",
    "pokefirered/data/mb_ereader.gba",
}
FORBIDDEN_TRACKED_SUFFIXES = (".sav", ".state", ".ss0", ".ss1")
CRITICAL_PREVIEWS = (
    "docs/screenshots/intro/preview.png",
    "docs/screenshots/cerrado-bloom/preview.png",
    "docs/screenshots/caatinga-expanded-clearing/preview.png",
    "docs/screenshots/atlantic-southern-stream/preview.png",
    "docs/screenshots/pantanal-northern-lagoon/preview.png",
    "docs/screenshots/rare-lands-lagoon/preview.png",
    "docs/screenshots/campaign-epilogue/preview.png",
    "docs/screenshots/sanctuary-village-return/preview.png",
)


def digest(path: Path, algorithm: str) -> str:
    hasher = hashlib.new(algorithm)
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def load_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as source:
        return json.load(source)


def tracked_files() -> list[str]:
    result = subprocess.run(
        ["git", "-C", str(ROOT), "ls-files", "-z"],
        check=True,
        capture_output=True,
    )
    return [entry.decode() for entry in result.stdout.split(b"\0") if entry]


def check(rom: Path) -> dict:
    campaign_path = ROOT / "docs/campaign-balance-validation.json"
    pantanal_path = ROOT / "docs/pantanal-checkpoint-validation.json"
    atlantic_path = ROOT / "docs/atlantic-forest-garden-validation.json"
    campaign = load_json(campaign_path)
    pantanal = load_json(pantanal_path)
    atlantic = load_json(atlantic_path)

    assert rom.is_file(), rom
    assert rom.stat().st_size == EXPECTED_ROM_SIZE, rom.stat().st_size
    rom_sha1 = digest(rom, "sha1")
    assert campaign["result"] == "PASS"
    assert campaign["rom_sha1"] == rom_sha1
    assert campaign["partners"] == ["capivagua", "ararafogo", "tatupedra"]
    assert set(campaign["stages"]) == {
        "mission", "second", "third", "fourth", "fifth", "ending"
    }
    assert all(
        stage["spread"] <= campaign["max_cycle_spread"]
        for stage in campaign["stages"].values()
    )
    assert campaign["minimum_observed_health"]["percent"] >= (
        campaign["min_remaining_health_percent"]
    )

    route4 = ROOT / "pokefirered/data/layouts/Route4/map.bin"
    assert pantanal["result"] == "PASS"
    assert pantanal["rom_sha1"] == rom_sha1
    assert pantanal["route4_map_sha256"] == digest(route4, "sha256")
    assert pantanal["assertions"]["fresh_full_campaigns_current_hash"] == 3
    assert pantanal["assertions"]["campaign_battles"] == 18
    assert pantanal["assertions"]["all_five_stones_and_ending"] is True
    assert pantanal["assertions"]["normal_save_continue_after_each_stage"] is True
    assert pantanal["assertions"]["pantanal_defeat_retries_current_hash"] >= 1

    route3 = ROOT / "pokefirered/data/layouts/Route3/map.bin"
    assert atlantic["result"] == "PASS"
    assert atlantic["route3_map_sha256"] == digest(route3, "sha256")

    validation_files = sorted((ROOT / "docs").glob("*-validation.json"))
    for validation_file in validation_files:
        load_json(validation_file)

    tracked = tracked_files()
    tracked_gba = sorted(path for path in tracked if path.lower().endswith(".gba"))
    forbidden = sorted(
        path for path in tracked
        if path.lower().endswith(FORBIDDEN_TRACKED_SUFFIXES)
    )
    assert set(tracked_gba) <= ALLOWED_TRACKED_GBA, tracked_gba
    assert not forbidden, forbidden
    assert "pokefirered/pokefirered_rev1.gba" not in tracked

    for preview in CRITICAL_PREVIEWS:
        preview_path = ROOT / preview
        assert preview_path.is_file(), preview
        assert preview_path.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"), preview

    return {
        "scope": (
            "Source-build readiness gate for the minimum five-habitat campaign; "
            "this is not a certification of a finished game or a distributed ROM."
        ),
        "result": "PASS",
        "rom_sha1": rom_sha1,
        "rom_size_bytes": rom.stat().st_size,
        "campaign": {
            "fresh_partners": len(campaign["partners"]),
            "battle_stages_per_partner": len(campaign["stages"]),
            "campaign_battles": 18,
            "five_stones_and_ending": True,
            "save_continue_each_stage": True,
            "max_cycle_spread": max(
                stage["spread"] for stage in campaign["stages"].values()
            ),
            "minimum_remaining_health_percent": campaign[
                "minimum_observed_health"
            ]["percent"],
            "pantanal_defeat_retries": pantanal["assertions"][
                "pantanal_defeat_retries_current_hash"
            ],
        },
        "maps": {
            "route3_sha256": digest(route3, "sha256"),
            "route4_sha256": digest(route4, "sha256"),
        },
        "repository": {
            "validation_json_files_parsed": len(validation_files),
            "tracked_gba": tracked_gba,
            "tracked_save_or_state_files": forbidden,
            "built_rom_tracked": False,
        },
        "critical_previews": {
            "count": len(CRITICAL_PREVIEWS),
            "png_files_present": True,
            "paths": list(CRITICAL_PREVIEWS),
        },
        "distribution": {
            "commercial_rom_included": False,
            "ips_patch": "UNRUN",
            "reason": (
                "An IPS patch requires a user-supplied clean FireRed Rev. 1 ROM; "
                "no commercial base ROM is stored or fetched by this project."
            ),
        },
        "limits": [
            "Earlier prototype saves and cross-build emulator states are unsupported.",
            "Some distant maps, interface elements, music and secondary text remain inherited.",
            "The deterministic emulator matrix is regression evidence, not final balance certification.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--rom",
        type=Path,
        default=ROOT / "pokefirered/pokefirered_rev1.gba",
    )
    args = parser.parse_args()
    print(json.dumps(check(args.rom.resolve()), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
