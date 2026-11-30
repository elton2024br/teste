"""Add flowers and a stream beside the Mata Atlântica mission.

The flowers sit east of the Pantanal transition trigger, outside the campaign
corridor.  The converter keeps the existing elevation/collision attributes and
does not move the agent, player entry or trigger cells.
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
SOUTHERN_STREAM = {
    (x, y): WATER_RIGHT_EDGE if x == 11 else WATER_METATILE
    for y in range(12, 15)
    for x in range(2, 12)
}
CAMPAIGN_CELLS = {(5, 8), (5, 9), (6, 9)}
EXPECTED_OLD = {
    FLOWER_METATILE, 0x008, 0x010,
    0x068, 0x069, 0x06B, 0x06C, 0x06D, 0x071, 0x072, 0x0BB, 0x1F2,
    WATER_METATILE, WATER_RIGHT_EDGE,
}


def main():
    blocks = list(struct.unpack(f"<{WIDTH * HEIGHT}H", MAP.read_bytes()))
    assert FLOWER_CELLS.isdisjoint(CAMPAIGN_CELLS)
    assert set(SOUTHERN_STREAM).isdisjoint(CAMPAIGN_CELLS)
    for x, y in sorted(FLOWER_CELLS):
        index = y * WIDTH + x
        old_metatile = blocks[index] & 0x3FF
        assert old_metatile in EXPECTED_OLD, (x, y, hex(blocks[index]))
        blocks[index] = (blocks[index] & 0xFC00) | FLOWER_METATILE
    for (x, y), new_metatile in sorted(SOUTHERN_STREAM.items()):
        index = y * WIDTH + x
        old_metatile = blocks[index] & 0x3FF
        assert old_metatile in EXPECTED_OLD, (x, y, hex(blocks[index]))
        blocks[index] = (blocks[index] & 0xFC00) | new_metatile
    MAP.write_bytes(struct.pack(f"<{WIDTH * HEIGHT}H", *blocks))
    print(
        "Installed four flowering Mata Atlântica cells and a 30-cell stream; "
        "attributes preserved."
    )


if __name__ == "__main__":
    main()
