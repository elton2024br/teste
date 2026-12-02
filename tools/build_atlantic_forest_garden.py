"""Add a raised grove, flowers and a stream to the Mata Atlântica mission.

The flowers sit east of the Pantanal transition trigger, outside the campaign
corridor.  The raised grove replaces only the rocky interior of the northern
plateau, keeping its cliff frame.  The converter preserves existing elevation
and collision attributes and does not move the agent, player entry or trigger.
"""

from pathlib import Path
import struct


ROOT = Path(__file__).resolve().parents[1]
MAP = ROOT / "pokefirered/data/layouts/Route3/map.bin"
WIDTH = 84
HEIGHT = 20

FLOWER_METATILE = 0x004
WATER_METATILE = 0x12B
WATER_RIGHT_EDGE = 0x12C
FLOWER_CELLS = {(8, 8), (11, 8), (9, 10), (12, 10)}
NORTHERN_GROVE_CELLS = {
    *((x, y) for y in range(2, 5) for x in range(2, 9)),
    *((x, 5) for x in range(3, 8)),
}
NORTHERN_GROVE_FLOWERS = {(3, 3), (7, 3), (4, 5), (6, 5)}
EASTERN_MEADOW_CELLS = (
    {(x, 3) for x in range(13, 18)}
    | {(x, y) for y in range(4, 6) for x in range(11, 18)}
)
EASTERN_MEADOW_FLOWERS = {(14, 3), (16, 4), (15, 5)}
SOUTHERN_STREAM = {
    (x, y): WATER_RIGHT_EDGE if x == 11 else WATER_METATILE
    for y in range(12, 15)
    for x in range(2, 12)
}
CAMPAIGN_CELLS = {(5, 8), (5, 9), (6, 9)}
EXPECTED_OLD = {
    FLOWER_METATILE, 0x008, 0x010,
    0x009, 0x011, 0x071,
    0x068, 0x069, 0x06B, 0x06C, 0x06D, 0x071, 0x072, 0x0BB, 0x1F2,
    0x0D9, 0x0E1, 0x0E2, 0x107,
    WATER_METATILE, WATER_RIGHT_EDGE,
}


def main():
    blocks = list(struct.unpack(f"<{WIDTH * HEIGHT}H", MAP.read_bytes()))
    assert FLOWER_CELLS.isdisjoint(CAMPAIGN_CELLS)
    assert NORTHERN_GROVE_CELLS.isdisjoint(CAMPAIGN_CELLS)
    assert NORTHERN_GROVE_FLOWERS <= NORTHERN_GROVE_CELLS
    assert EASTERN_MEADOW_CELLS.isdisjoint(CAMPAIGN_CELLS)
    assert EASTERN_MEADOW_FLOWERS <= EASTERN_MEADOW_CELLS
    assert set(SOUTHERN_STREAM).isdisjoint(CAMPAIGN_CELLS)
    for x, y in sorted(NORTHERN_GROVE_CELLS):
        index = y * WIDTH + x
        old_metatile = blocks[index] & 0x3FF
        assert old_metatile in EXPECTED_OLD, (x, y, hex(blocks[index]))
        if (x, y) in NORTHERN_GROVE_FLOWERS:
            new_metatile = FLOWER_METATILE
        elif y % 2:
            new_metatile = 0x008 if x % 2 == 0 else 0x009
        else:
            new_metatile = 0x010 if x % 2 == 0 else 0x011
        blocks[index] = (blocks[index] & 0xFC00) | new_metatile
    for x, y in sorted(FLOWER_CELLS):
        index = y * WIDTH + x
        old_metatile = blocks[index] & 0x3FF
        assert old_metatile in EXPECTED_OLD, (x, y, hex(blocks[index]))
        blocks[index] = (blocks[index] & 0xFC00) | FLOWER_METATILE
    for x, y in sorted(EASTERN_MEADOW_CELLS):
        index = y * WIDTH + x
        old_metatile = blocks[index] & 0x3FF
        assert old_metatile in EXPECTED_OLD, (x, y, hex(blocks[index]))
        if (x, y) in EASTERN_MEADOW_FLOWERS:
            new_metatile = FLOWER_METATILE
        elif y % 2:
            new_metatile = 0x008 if x % 2 == 0 else 0x009
        else:
            new_metatile = 0x010 if x % 2 == 0 else 0x011
        blocks[index] = (blocks[index] & 0xFC00) | new_metatile
    for (x, y), new_metatile in sorted(SOUTHERN_STREAM.items()):
        index = y * WIDTH + x
        old_metatile = blocks[index] & 0x3FF
        assert old_metatile in EXPECTED_OLD, (x, y, hex(blocks[index]))
        blocks[index] = (blocks[index] & 0xFC00) | new_metatile
    MAP.write_bytes(struct.pack(f"<{WIDTH * HEIGHT}H", *blocks))
    print(
        "Installed a 26-cell raised grove, four mission flowers, a 19-cell "
        "eastern meadow and a 30-cell stream; attributes preserved."
    )


if __name__ == "__main__":
    main()
