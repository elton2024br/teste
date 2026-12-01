#!/usr/bin/env python3
"""Run the complete campaign for every partner and compare battle effort."""

import argparse
import json
import subprocess
import sys
from pathlib import Path


PARTNERS = ("capivagua", "ararafogo", "tatupedra")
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
        raise AssertionError(f"Output directory is not empty: {args.output}")
    args.output.mkdir(parents=True, exist_ok=True)

    script_dir = Path(__file__).resolve().parent
    common = (("runner", args.runner), ("rom", args.rom), ("symbols", args.symbols))
    mission_output = args.output / "mission"
    mission_command = [
        sys.executable, str(script_dir / "check_mission.py"),
        "--runner", str(args.runner), "--rom", str(args.rom),
        "--symbols", str(args.symbols), "--output", str(mission_output),
        "--partners", *PARTNERS,
    ]
    subprocess.run(mission_command, check=True)

    mission = load_result(mission_output)
    mission_cases = {case["partner"]: case for case in mission["cases"]}
    assert set(mission_cases) == set(PARTNERS), mission_cases
    rom_hash = mission["rom_sha1"]
    cycles = {
        partner: {"mission": mission_cases[partner]["battle_input_cycles"]}
        for partner in PARTNERS
    }
    for case in mission_cases.values():
        assert case["result"] == "PASS", case

    previous = {partner: mission_output for partner in PARTNERS}
    for stage, script, source_argument in STAGES:
        current = {}
        for partner in PARTNERS:
            output = args.output / f"{partner}-{stage}"
            run(script_dir, script, common, (
                (source_argument, previous[partner]),
                ("partner", partner),
                ("output", output),
            ))
            result = load_result(output)
            assert result["result"] == "PASS", result
            assert result["partner"] == partner, result
            assert result["rom_sha1"] == rom_hash, result
            cycles[partner][stage] = result["battle_input_cycles"]
            current[partner] = output
        previous = current

    stage_spreads = {}
    for stage in ("mission", *(stage for stage, _, _ in STAGES)):
        stage_cycles = {partner: cycles[partner][stage] for partner in PARTNERS}
        spread = max(stage_cycles.values()) - min(stage_cycles.values())
        assert spread <= args.max_cycle_spread, (stage, stage_cycles, spread)
        stage_spreads[stage] = {
            "cycles": stage_cycles,
            "spread": spread,
        }

    report = {
        "scope": (
            "Regression matrix for natural victories through all five habitats and "
            "the ending. Input-cycle spread is a coarse regression guard, not a "
            "certification of final balance or optimal strategy."
        ),
        "result": "PASS",
        "rom_sha1": rom_hash,
        "partners": list(PARTNERS),
        "max_cycle_spread": args.max_cycle_spread,
        "battle_input_cycles": cycles,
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
    parser.add_argument(
        "--max-cycle-spread", type=int, default=20,
        help="maximum accepted difference between partners in one battle stage",
    )
    check(parser.parse_args())


if __name__ == "__main__":
    main()
