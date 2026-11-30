"""Install a dry Caatinga clearing and northern mesa around the third mission.

The campaign still reuses Pewter City's wider layout.  This localized patch
replaces the inherited plaza beneath and west of the mission agent with the
walkable dry-ground metatile already used by the campaign trail.
Object positions, the eastbound trigger and the layout attributes stay intact.
The mesa replaces inherited buildings with a blocked native cliff composition;
its two obsolete interior warps therefore remain unreachable.
"""

from pathlib import Path
import struct


ROOT = Path(__file__).resolve().parents[1]
MAP = ROOT / "pokefirered/data/layouts/PewterCity/map.bin"
WIDTH = 48
HEIGHT = 40

DRY_GROUND_METATILE = 0x0D4
CLIFF_LEFT = 0x073
CLIFF_RIGHT = 0x075
CLIFF_BOTTOM_LEFT = 0x07B
CLIFF_BOTTOM = 0x07C
CLIFF_BOTTOM_RIGHT = 0x07D
CLIFF_FOOT = 0x087
BLOCKED_RIDGE_ATTRIBUTE = 0x0400
# Four flowering cells remain as small islands of drought-resistant growth.
BLOOM_CELLS = {(29, 8), (31, 8), (28, 9), (30, 9)}
CLEARING_CELLS = ({(x, y) for x in range(14, 32) for y in range(8, 12)}
                  - BLOOM_CELLS)
SOUTHERN_CLEARING_CELLS = {
    (x, y) for x in range(22, 32) for y in range(12, 15)
}
NORTHERN_MESA = {
    (x, y): (
        CLIFF_BOTTOM_LEFT if x == 12 else
        CLIFF_BOTTOM_RIGHT if x == 27 else
        CLIFF_BOTTOM
    ) if y == 6 else (
        CLIFF_LEFT if x == 12 else
        CLIFF_RIGHT if x == 27 else
        DRY_GROUND_METATILE
    )
    for y in range(2, 7)
    for x in range(12, 28)
}
MESA_FOOT_CELLS = {(16, 7), (17, 7), (18, 7)}
CAMPAIGN_CELLS = {(23, 8), (23, 9), (24, 9)}
CONTEXT_SIGN_CELL = {(19, 7)}
EXPECTED_OLD = {
    0x001, 0x004, 0x005, 0x008, 0x009,
    0x073, 0x075, 0x07B, 0x07C, 0x07D, 0x087, 0x0E6,
    0x1B9, 0x1BA, 0x1BB, 0x1BC,
    0x1C0, 0x1C1, 0x1C2, 0x1C3, 0x1C4, 0x1C9,
    0x28D, 0x290, 0x291, 0x293, 0x294, 0x295, 0x296,
    0x298, 0x299, 0x29B, 0x29C, 0x29D, 0x29E,
    0x2A0, 0x2A1, 0x2A2, 0x2A3, 0x2A4, 0x2A5, 0x2A6,
    0x2A8, 0x2A9, 0x2AA, 0x2AB, 0x2AC, 0x2AD, 0x2AE,
    0x2B2, 0x2B3, 0x2B4, 0x2BA, 0x2BB, 0x2BC, 0x2CE,
    DRY_GROUND_METATILE,
}


def main():
    blocks = list(struct.unpack(f"<{WIDTH * HEIGHT}H", MAP.read_bytes()))
    assert CAMPAIGN_CELLS <= CLEARING_CELLS
    assert SOUTHERN_CLEARING_CELLS.isdisjoint(CAMPAIGN_CELLS)
    assert set(NORTHERN_MESA).isdisjoint(CAMPAIGN_CELLS)
    assert set(NORTHERN_MESA).isdisjoint(CONTEXT_SIGN_CELL)
    assert MESA_FOOT_CELLS.isdisjoint(CAMPAIGN_CELLS)
    assert MESA_FOOT_CELLS.isdisjoint(CONTEXT_SIGN_CELL)
    for (x, y), new_metatile in sorted(NORTHERN_MESA.items()):
        index = y * WIDTH + x
        old_metatile = blocks[index] & 0x3FF
        assert old_metatile in EXPECTED_OLD, (x, y, hex(blocks[index]))
        blocks[index] = BLOCKED_RIDGE_ATTRIBUTE | new_metatile
    for x, y in sorted(MESA_FOOT_CELLS):
        index = y * WIDTH + x
        old_metatile = blocks[index] & 0x3FF
        assert old_metatile in EXPECTED_OLD, (x, y, hex(blocks[index]))
        blocks[index] = BLOCKED_RIDGE_ATTRIBUTE | CLIFF_FOOT
    for x, y in sorted(CLEARING_CELLS):
        index = y * WIDTH + x
        old_metatile = blocks[index] & 0x3FF
        assert old_metatile in EXPECTED_OLD, (x, y, hex(blocks[index]))
        blocks[index] = (blocks[index] & 0xFC00) | DRY_GROUND_METATILE
    for x, y in sorted(SOUTHERN_CLEARING_CELLS):
        index = y * WIDTH + x
        old_metatile = blocks[index] & 0x3FF
        assert old_metatile in EXPECTED_OLD, (x, y, hex(blocks[index]))
        blocks[index] = (blocks[index] & 0xFC00) | DRY_GROUND_METATILE
    MAP.write_bytes(struct.pack(f"<{WIDTH * HEIGHT}H", *blocks))
    print(
        "Installed an 80-cell Caatinga mesa, continuous foot and 98-cell dry "
        "clearing; four blooms preserved."
    )


if __name__ == "__main__":
    main()
