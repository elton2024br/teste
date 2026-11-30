"""Build flowering grassland, a watering hole and a ridge in Campo Cerrado.

The features stay away from the short campaign corridor to the Caatinga
trigger. The ridge and water are explicitly blocked while the flowers preserve
their existing elevation and collision attributes.
"""

from pathlib import Path
import struct


ROOT = Path(__file__).resolve().parents[1]
MAP = ROOT / "pokefirered/data/layouts/Route2/map.bin"
WIDTH = 24
HEIGHT = 80

FLOWER_METATILE = 0x004
WATER_METATILE = 0x12B
WATER_RIGHT_EDGE = 0x12C
CLIFF_LEFT = 0x073
CLIFF_RIGHT = 0x075
CLIFF_BOTTOM_LEFT = 0x07B
CLIFF_BOTTOM_RIGHT = 0x07D
BLOCKED_ATTRIBUTE = 0x0400
FLOWER_CELLS = {(7, 67), (10, 67), (6, 71), (8, 71)}
WATERING_HOLE = {
    (x, y): WATER_RIGHT_EDGE if x == 6 else WATER_METATILE
    for y in range(73, 77)
    for x in range(4, 7)
}
EASTERN_RIDGE = {
    (14, y): CLIFF_BOTTOM_LEFT if y == 76 else CLIFF_LEFT
    for y in range(66, 77)
} | {
    (15, y): CLIFF_BOTTOM_RIGHT if y == 76 else CLIFF_RIGHT
    for y in range(66, 77)
}
CAMPAIGN_CELLS = {(11, 70), (11, 71), (10, 71), (10, 70), (10, 69)}
CONTEXT_SIGN_CELL = {(7, 73)}
EXPECTED_OLD = {
    0x001, FLOWER_METATILE, 0x008, 0x009, 0x00E, 0x00F, 0x010, 0x011,
    0x014, 0x016, 0x017, 0x01E, 0x01F, 0x026, 0x027,
    CLIFF_LEFT, CLIFF_RIGHT, CLIFF_BOTTOM_LEFT, CLIFF_BOTTOM_RIGHT,
    0x0D4, 0x0DB, 0x0DC, 0x0DD, 0x0E3, 0x0E4, 0x103,
    WATER_METATILE, WATER_RIGHT_EDGE,
}


def main():
    blocks = list(struct.unpack(f"<{WIDTH * HEIGHT}H", MAP.read_bytes()))
    assert FLOWER_CELLS.isdisjoint(CAMPAIGN_CELLS)
    assert set(WATERING_HOLE).isdisjoint(CAMPAIGN_CELLS | CONTEXT_SIGN_CELL)
    assert set(EASTERN_RIDGE).isdisjoint(CAMPAIGN_CELLS | CONTEXT_SIGN_CELL)
    for x, y in sorted(FLOWER_CELLS):
        index = y * WIDTH + x
        old_metatile = blocks[index] & 0x3FF
        assert old_metatile in EXPECTED_OLD, (x, y, hex(blocks[index]))
        blocks[index] = (blocks[index] & 0xFC00) | FLOWER_METATILE
    for (x, y), new_metatile in sorted(WATERING_HOLE.items()):
        index = y * WIDTH + x
        old_metatile = blocks[index] & 0x3FF
        assert old_metatile in EXPECTED_OLD, (x, y, hex(blocks[index]))
        blocks[index] = BLOCKED_ATTRIBUTE | new_metatile
    for (x, y), new_metatile in sorted(EASTERN_RIDGE.items()):
        index = y * WIDTH + x
        old_metatile = blocks[index] & 0x3FF
        assert old_metatile in EXPECTED_OLD, (x, y, hex(blocks[index]))
        blocks[index] = BLOCKED_ATTRIBUTE | new_metatile
    MAP.write_bytes(struct.pack(f"<{WIDTH * HEIGHT}H", *blocks))
    print(
        "Installed four flowering cells, a 12-cell watering hole and a "
        "22-cell eastern ridge in Campo Cerrado."
    )


if __name__ == "__main__":
    main()
