"""Continue a native third-mission save through Mata Atlântica and stone four."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil

from check_intro import Emulator
from check_starters import press_a
from check_defeat_recovery import dismiss, snapshot
from check_second_habitat import key_items, party_health
from party_recovery import (apply_two_member_recovery_fixture,
                            assert_party_fully_recovered, active_battle_health,
                            party_battle_health, party_identities)


def visit_atlantic_ranger(emu, symbols, shot):
    """Read the habitat dialogue and return to the campaign axis."""
    assert snapshot(emu, symbols)["position"] == [5, 9]
    emu.send("run 16 16\nrun 0 180")
    assert snapshot(emu, symbols)["position"] == [6, 9]
    assert emu.read(symbols["sLockFieldControls"]) != 0
    dismiss(emu)
    emu.send("run 16 48\nrun 0 60\nrun 64 4\nrun 0 30\n"
             + press_a(1, 180))
    assert snapshot(emu, symbols)["position"] == [9, 9]
    assert emu.read(symbols["sLockFieldControls"]) != 0
    emu.send(f"shot {shot}")
    dismiss(emu)
    emu.send("run 32 48\nrun 0 180")
    assert snapshot(emu, symbols)["position"] == [6, 9]
    assert emu.read(symbols["sLockFieldControls"]) != 0
    dismiss(emu)
    emu.send("run 32 16\nrun 0 60\nrun 64 4\nrun 0 30")
    assert snapshot(emu, symbols)["position"] == [5, 9]


def campaign_flag_bytes(emu, symbols):
    block1 = emu.read(symbols["gSaveBlock1Ptr"], 32)
    return tuple(emu.read(block1 + offset) for offset in (0xF75, 0xF76, 0xF77))


def fight_atlantic_agent(emu, symbols, battle_shot=None, switch_handlers=None,
                         battle_stats=None):
    captured = False
    switches = 0
    for cycle in range(260):
        handler = emu.read(symbols["gBattlerControllerFuncs"], 32) & ~1
        if switch_handlers is not None and handler in switch_handlers:
            assert switches == 0, switches
            emu.send("run 128 12\nrun 0 30\n" + press_a(2, 180))
            switches += 1
            continue
        if handler == symbols["HandleInputChooseMove"]:
            assert emu.read(symbols["gMoveSelectionCursor"]) == 0
            if battle_stats is not None:
                battle_stats["move_selections"] = (
                    battle_stats.get("move_selections", 0) + 1
                )
                battle_stats["last_move_selection_health"] = active_battle_health(
                    emu, symbols
                )
                battle_stats["last_move_selection_party_health"] = (
                    party_battle_health(emu, symbols)
                )
            if battle_shot is not None and not captured:
                emu.send(f"shot {battle_shot}")
                captured = True
        emu.send(press_a(1, 90))
        state = snapshot(emu, symbols)
        assert state["map"] == "3/21", ("left fourth habitat", state)
        if campaign_flag_bytes(emu, symbols)[2] & 0x20:
            assert emu.read(symbols["gBattleOutcome"]) == 1, "expected B_OUTCOME_WON"
            if battle_stats is not None:
                battle_stats["mandatory_switches"] = switches
            return cycle + 1
    raise AssertionError("Mata Atlântica agent battle did not finish")


def check(args):
    args.output.mkdir(parents=True, exist_ok=True)
    assert not any(args.output.iterdir()), "Use a fresh output directory."
    digest = hashlib.sha1(args.rom.read_bytes()).hexdigest()
    third = json.loads((args.third_habitat_results / "results.json").read_text())
    assert third["rom_sha1"] == digest
    assert third["partner"] == args.partner
    source = args.third_habitat_results / "third-habitat.sav"
    source_hash = hashlib.sha256(source.read_bytes()).hexdigest()
    save = args.output / "fourth-habitat.sav"
    shutil.copyfile(source, save)
    symbols = {p[2]: int(p[0], 16) for line in args.symbols.read_text().splitlines()
               if len(p := line.split()) == 3}

    emu = Emulator(args, "fourth-habitat", save, test_writes=args.recovery_fixture)
    try:
        emu.send("run 0 300\nrun 8 20\nrun 0 100\n"
                 "run 1 30\nrun 0 1200\nrun 2 30\nrun 0 1200")
        initial = snapshot(emu, symbols)
        assert initial == third["continued"], (initial, third["continued"])
        identities = party_identities(emu, symbols)
        assert identities == third.get("party_identities", identities)
        assert campaign_flag_bytes(emu, symbols) == (0xFF, 0x00, 0x00)
        items = key_items(emu, symbols)
        assert items.get(361) == items.get(362) == items.get(363) == 1
        assert 364 not in items
        fixture_before = None
        if args.recovery_fixture:
            fixture_before = apply_two_member_recovery_fixture(
                emu, symbols, add_second_member=False
            )

        # The tile east of the Caatinga checkpoint is the provisional exit.
        emu.send("run 16 20\nrun 0 600\nrun 64 12\nrun 0 60")
        entered = snapshot(emu, symbols)
        assert entered["map"] == "3/21" and entered["position"] == [5, 9], entered
        emu.send(f"shot {args.output / 'atlantic-entry.ppm'}")
        visit_atlantic_ranger(emu, symbols, args.output / "atlantic-ranger.ppm")

        emu.send(press_a(2, 180))
        battle_stats = {"move_selections": 0}
        cycles = fight_atlantic_agent(
            emu, symbols, args.output / "atlantic-battle.ppm",
            battle_stats=battle_stats,
        )
        for _ in range(10):
            if campaign_flag_bytes(emu, symbols)[2] & 0x40:
                break
            emu.send(press_a(1, 180))
        emu.send("run 0 300")
        emu.send(f"shot {args.output / 'forest-stone-message.ppm'}")
        for _ in range(8):
            if emu.read(symbols["sLockFieldControls"]) == 0:
                break
            emu.send("run 2 12\nrun 0 180")
        rewarded = snapshot(emu, symbols)
        rewarded_flags = campaign_flag_bytes(emu, symbols)
        assert rewarded_flags == (0xFF, 0x00, 0x60), rewarded_flags
        items = key_items(emu, symbols)
        assert all(items.get(item) == 1 for item in (361, 362, 363, 364)), items
        healed = party_health(emu, symbols)
        assert healed and all(hp == max_hp and hp > 0 for hp, max_hp in healed), healed
        full_recovery = (assert_party_fully_recovered(emu, symbols)
                         if args.recovery_fixture else None)
        assert emu.read(symbols["sLockFieldControls"]) == 0
        assert party_identities(emu, symbols) == identities
        emu.send(f"shot {args.output / 'forest-stone.ppm'}")

        emu.send("run 8 12\nrun 0 60\n" + "run 128 12\nrun 0 20\n" * 3
                 + "run 1 12\nrun 0 240\nrun 1 12\nrun 0 240\n"
                 + "run 1 12\nrun 0 600")
    finally:
        emu.close()

    emu = Emulator(args, "fourth-habitat-continue", save)
    try:
        emu.send("run 0 300\nrun 8 20\nrun 0 100\n"
                 "run 1 30\nrun 0 1200\nrun 2 30\nrun 0 1200")
        continued = snapshot(emu, symbols)
        assert continued == rewarded, (rewarded, continued)
        continued_flags = campaign_flag_bytes(emu, symbols)
        assert continued_flags == rewarded_flags
        items_after = key_items(emu, symbols)
        assert all(items_after.get(item) == 1 for item in (361, 362, 363, 364))
        continued_recovery = (assert_party_fully_recovered(emu, symbols)
                              if args.recovery_fixture else None)
        continued_identities = party_identities(emu, symbols)
        assert continued_identities == identities
        emu.send(f"shot {args.output / 'continued.ppm'}")
    finally:
        emu.close()

    assert hashlib.sha256(source.read_bytes()).hexdigest() == source_hash
    report = dict(
        rom_sha1=digest,
        result="PASS",
        source_save_sha256=source_hash,
        partner=args.partner,
        source_third_habitat="fresh third mission with ordinary save/Continue",
        test_writes=args.recovery_fixture,
        recovery_fixture_before=fixture_before,
        full_recovery=full_recovery,
        continued_recovery=continued_recovery,
        party_identities=continued_identities,
        initial=initial,
        entered=entered,
        battle_input_cycles=cycles,
        battle_move_selections=battle_stats["move_selections"],
        last_move_selection_health=battle_stats["last_move_selection_health"],
        last_move_selection_party_health=
        battle_stats["last_move_selection_party_health"],
        rewarded=rewarded,
        rewarded_flag_bytes=list(rewarded_flags),
        continued=continued,
        continued_flag_bytes=list(continued_flags),
        healed_party=healed,
        stones={"water": items_after[361], "roots": items_after[362],
                "drought": items_after[363], "forest": items_after[364]},
        scope=("Native third-mission save; Caatinga east transition; Mata Atlântica "
               "battle, four unique key items, normal save and Continue. Uses "
               "provisional inherited map art and does not validate habitat five."
               + (" The opt-in recovery fixture changes only the two-member party's "
                  "condition to verify full-team HP/status/PP recovery."
                  if args.recovery_fixture else "")),
    )
    (args.output / "results.json").write_text(json.dumps(report, indent=2) + "\n")
    print("fourth habitat/battle/forest stone/save/Continue: PASS", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for name in ["runner", "rom", "symbols", "third-habitat-results", "output"]:
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--partner", required=True,
                        choices=["capivagua", "ararafogo", "tatupedra"])
    parser.add_argument("--recovery-fixture", action="store_true")
    check(parser.parse_args())
