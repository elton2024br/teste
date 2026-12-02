#!/usr/bin/env python3
"""Run the complete campaign for all three natural two-member teams."""

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path


PARTNERS = ("capivagua", "ararafogo", "tatupedra")
CAPTURE_DELAYS = {"capivagua": 30, "ararafogo": 0, "tatupedra": 60}
STAGES = (
    ("second", "check_second_habitat.py", "first-mission-results"),
    ("third", "check_third_habitat.py", "second-habitat-results"),
    ("fourth", "check_fourth_habitat.py", "third-habitat-results"),
    ("fifth", "check_fifth_habitat.py", "fourth-habitat-results"),
    ("ending", "check_campaign_ending.py", "fifth-habitat-results"),
)


def load_result(path):
    with (path / "results.json").open(encoding="utf-8") as handle:
        return json.load(handle)


def run(script_dir, script, common, extra):
    command = [sys.executable, str(script_dir / script)]
    for name, value in (*common, *extra):
        command.extend((f"--{name}", str(value)))
    subprocess.run(command, check=True)


def check(args):
    if args.output.exists() and any(args.output.iterdir()):
        assert args.resume and not (args.output / "results.json").exists(), (
            f"Output directory is not resumable: {args.output}"
        )
    args.output.mkdir(parents=True, exist_ok=True)

    script_dir = Path(__file__).resolve().parent
    common = (("runner", args.runner), ("rom", args.rom),
              ("symbols", args.symbols))
    previous = {}
    teams = {}
    captures = {}
    cycles = {partner: {} for partner in PARTNERS}
    move_selections = {partner: {} for partner in PARTNERS}
    remaining_health = {partner: {} for partner in PARTNERS}
    remaining_party_health = {partner: {} for partner in PARTNERS}
    switches = {}
    rom_hash = hashlib.sha1(args.rom.read_bytes()).hexdigest()

    for partner in PARTNERS:
        capture_output = args.output / f"{partner}-capture"
        if not (args.resume and (capture_output / "results.json").is_file()):
            run(script_dir, "check_capture.py", common, (
                ("partner", partner),
                ("capture-delay-frames", CAPTURE_DELAYS[partner]),
                ("output", capture_output),
            ))
        capture = load_result(capture_output)
        assert capture["result"] == "PASS" and capture["starter"] == partner, capture
        assert capture["rom_sha1"] == rom_hash, capture
        captures[partner] = {
            "wild_species": capture["wild_species"],
            "wild_level": capture["wild_level"],
            "throws": capture["throws"],
            "capsules_after": capture["capsules_after"],
            "capture_delay_frames": capture["capture_delay_frames"],
        }
        teams[partner] = capture["party_identities"]

        mission_output = args.output / f"{partner}-mission"
        if not (args.resume and (mission_output / "results.json").is_file()):
            run(script_dir, "check_captured_first_mission.py", common, (
                ("capture-results", capture_output),
                ("output", mission_output),
            ))
        mission = load_result(mission_output)
        assert mission["result"] == "PASS" and mission["rom_sha1"] == rom_hash, mission
        case = mission["cases"][0]
        assert case["partner"] == partner and case["result"] == "PASS", case
        assert case["party_identities"] == teams[partner], case
        cycles[partner]["mission"] = case["battle_input_cycles"]
        move_selections[partner]["mission"] = case["battle_move_selections"]
        remaining_health[partner]["mission"] = case["last_move_selection_health"]
        remaining_party_health[partner]["mission"] = (
            case["last_move_selection_party_health"]
        )
        switches[partner] = case["battle_switches"]
        previous[partner] = mission_output

    for stage, script, source_argument in STAGES:
        current = {}
        for partner in PARTNERS:
            output = args.output / f"{partner}-{stage}"
            if not (args.resume and (output / "results.json").is_file()):
                run(script_dir, script, common, (
                    (source_argument, previous[partner]),
                    ("partner", partner),
                    ("output", output),
                ))
            result = load_result(output)
            assert result["result"] == "PASS", result
            assert result["partner"] == partner and result["rom_sha1"] == rom_hash, result
            assert result["party_identities"] == teams[partner], result
            cycles[partner][stage] = result["battle_input_cycles"]
            move_selections[partner][stage] = result["battle_move_selections"]
            remaining_health[partner][stage] = result["last_move_selection_health"]
            remaining_party_health[partner][stage] = (
                result["last_move_selection_party_health"]
            )
            current[partner] = output
        previous = current

    stage_spreads = {}
    health_percentages = {partner: {} for partner in PARTNERS}
    party_health_percentages = {partner: {} for partner in PARTNERS}
    minimum_active_health = None
    minimum_party_health = None
    for stage in ("mission", *(stage for stage, _, _ in STAGES)):
        stage_cycles = {partner: cycles[partner][stage] for partner in PARTNERS}
        spread = max(stage_cycles.values()) - min(stage_cycles.values())
        assert spread <= args.max_cycle_spread, (stage, stage_cycles, spread)
        stage_spreads[stage] = {"cycles": stage_cycles, "spread": spread}
        for partner in PARTNERS:
            hp, max_hp = remaining_health[partner][stage]
            percentage = hp * 100 // max_hp
            health_percentages[partner][stage] = percentage
            candidate = {"partner": partner, "stage": stage, "hp": hp,
                         "max_hp": max_hp, "percent": percentage}
            if (minimum_active_health is None
                    or percentage < minimum_active_health["percent"]):
                minimum_active_health = candidate

            party_health = remaining_party_health[partner][stage]
            party_hp = sum(member[0] for member in party_health)
            party_max_hp = sum(member[1] for member in party_health)
            party_percentage = party_hp * 100 // party_max_hp
            assert party_percentage >= args.min_remaining_health_percent, (
                partner, stage, party_health, party_percentage
            )
            party_health_percentages[partner][stage] = party_percentage
            party_candidate = {
                "partner": partner,
                "stage": stage,
                "hp": party_hp,
                "max_hp": party_max_hp,
                "percent": party_percentage,
            }
            if (minimum_party_health is None
                    or party_percentage < minimum_party_health["percent"]):
                minimum_party_health = party_candidate

    report = {
        "scope": (
            "Three deterministic natural captures followed by complete two-member "
            "campaigns. Cycle spread, selected moves, active HP and whole-party HP "
            "at the last move selection are regression guards for these recorded "
            "strategies, not catch-rate statistics, optimal switching or final "
            "balance certification."
        ),
        "result": "PASS",
        "rom_sha1": rom_hash,
        "partners": list(PARTNERS),
        "teams": teams,
        "captures": captures,
        "first_mission_switches": switches,
        "max_cycle_spread": args.max_cycle_spread,
        "min_remaining_health_percent": args.min_remaining_health_percent,
        "battle_input_cycles": cycles,
        "battle_move_selections": move_selections,
        "last_move_selection_health": remaining_health,
        "active_remaining_health_percent": health_percentages,
        "minimum_observed_active_health": minimum_active_health,
        "last_move_selection_party_health": remaining_party_health,
        "remaining_party_health_percent": party_health_percentages,
        "minimum_observed_party_health": minimum_party_health,
        "stages": stage_spreads,
    }
    with (args.output / "results.json").open("w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2)
        handle.write("\n")
    print(json.dumps(report, indent=2))


def main():
    parser = argparse.ArgumentParser()
    for name in ("runner", "rom", "symbols", "output"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    parser.add_argument("--max-cycle-spread", type=int, default=60)
    parser.add_argument("--min-remaining-health-percent", type=int, default=20,
                        help="minimum combined party HP at the last move selection")
    parser.add_argument("--resume", action="store_true",
                        help="reuse validated sub-results after an interruption")
    check(parser.parse_args())


if __name__ == "__main__":
    main()
