"""Install Pantanal water and wetland features without moving campaign cells."""

from pathlib import Path
import struct


ROOT = Path(__file__).resolve().parents[1]
MAP = ROOT / "pokefirered/data/layouts/Route4/map.bin"
WIDTH = 108
HEIGHT = 20

GRASS_METATILE = 0x008
FLOWER_METATILE = 0x004
WATER_METATILE = 0x12B
WATER_RIGHT_EDGE = 0x12C
ISLAND_CELLS = {(x, y) for x in range(4, 8) for y in range(8, 11)}
WATER_CELLS = ({(3, y) for y in range(8, 11)}
               | {(8, y) for y in range(8, 11)})
WESTERN_FLOOD = {
    (x, y): WATER_RIGHT_EDGE if x == 2 and y < 8 else WATER_METATILE
    for y in range(2, 13)
    for x in range(0, 3)
}
NORTHERN_CHANNEL = {
    (x, y): WATER_RIGHT_EDGE if x == 14 else WATER_METATILE
    for y in range(6, 8)
    for x in range(3, 15)
}
NORTHERN_LAGOON = {
    (x, y): WATER_RIGHT_EDGE if x == 14 else WATER_METATILE
    for y in range(2, 6)
    for x in range(10, 15)
}
EASTERN_WETLAND_CELLS = {(x, y) for y in range(8, 11) for x in range(9, 15)}
EASTERN_FLOWER_CELLS = {(11, 8), (13, 8), (10, 10), (12, 10), (14, 10)}
SOUTHERN_LAGOON = {
    (x, y): WATER_RIGHT_EDGE if x == 14 else WATER_METATILE
    for y in range(11, 14)
    for x in range(11, 15)
}
CENTRAL_SOUTHERN_WATER = {
    (x, y): WATER_METATILE
    for y in range(11, 14)
    for x in range(3, 11)
}
CAMPAIGN_CELLS = {(5, 8), (5, 9), (6, 9)}
EXPECTED_OLD = {
    FLOWER_METATILE, 0x00D, GRASS_METATILE, 0x0B7, 0x0D1, 0x0D9,
    WATER_METATILE, WATER_RIGHT_EDGE,
    0x048, 0x049, 0x04A, 0x04B,
    0x050, 0x051, 0x052, 0x053,
    0x058, 0x059, 0x05A, 0x05B,
    0x060, 0x061, 0x062,
    0x009, 0x071, 0x075, 0x07C, 0x081, 0x082, 0x08A, 0x08F, 0x0B2, 0x0B9,
    0x0D0, 0x0D2, 0x0FE, 0x0FF, 0x1F4,
    0x186, 0x187, 0x18F, 0x197, 0x19F,
}


def main():
    blocks = list(struct.unpack(f"<{WIDTH * HEIGHT}H", MAP.read_bytes()))
    assert CAMPAIGN_CELLS <= ISLAND_CELLS
    assert CAMPAIGN_CELLS.isdisjoint(WESTERN_FLOOD)
    assert CAMPAIGN_CELLS.isdisjoint(NORTHERN_CHANNEL)
    assert CAMPAIGN_CELLS.isdisjoint(NORTHERN_LAGOON)
    assert CAMPAIGN_CELLS.isdisjoint(EASTERN_WETLAND_CELLS)
    assert CAMPAIGN_CELLS.isdisjoint(SOUTHERN_LAGOON)
    assert CAMPAIGN_CELLS.isdisjoint(CENTRAL_SOUTHERN_WATER)
    assert EASTERN_FLOWER_CELLS <= EASTERN_WETLAND_CELLS
    for x, y in sorted(ISLAND_CELLS | WATER_CELLS):
        index = y * WIDTH + x
        old_metatile = blocks[index] & 0x3FF
        assert old_metatile in EXPECTED_OLD, (x, y, hex(blocks[index]))
        new_metatile = GRASS_METATILE if (x, y) in ISLAND_CELLS else WATER_METATILE
        blocks[index] = (blocks[index] & 0xFC00) | new_metatile
    for (x, y), new_metatile in sorted(WESTERN_FLOOD.items()):
        index = y * WIDTH + x
        old_metatile = blocks[index] & 0x3FF
        assert old_metatile in EXPECTED_OLD, (x, y, hex(blocks[index]))
        blocks[index] = (blocks[index] & 0xFC00) | new_metatile
    for (x, y), new_metatile in sorted(NORTHERN_CHANNEL.items()):
        index = y * WIDTH + x
        old_metatile = blocks[index] & 0x3FF
        assert old_metatile in EXPECTED_OLD, (x, y, hex(blocks[index]))
        blocks[index] = (blocks[index] & 0xFC00) | new_metatile
    for (x, y), new_metatile in sorted(NORTHERN_LAGOON.items()):
        index = y * WIDTH + x
        old_metatile = blocks[index] & 0x3FF
        assert old_metatile in EXPECTED_OLD, (x, y, hex(blocks[index]))
        blocks[index] = (blocks[index] & 0xFC00) | new_metatile
    for x, y in sorted(EASTERN_WETLAND_CELLS):
        index = y * WIDTH + x
        old_metatile = blocks[index] & 0x3FF
        assert old_metatile in EXPECTED_OLD, (x, y, hex(blocks[index]))
        new_metatile = (FLOWER_METATILE if (x, y) in EASTERN_FLOWER_CELLS
                        else GRASS_METATILE)
        blocks[index] = (blocks[index] & 0xFC00) | new_metatile
    for (x, y), new_metatile in sorted(SOUTHERN_LAGOON.items()):
        index = y * WIDTH + x
        old_metatile = blocks[index] & 0x3FF
        assert old_metatile in EXPECTED_OLD, (x, y, hex(blocks[index]))
        blocks[index] = (blocks[index] & 0xFC00) | new_metatile
    for (x, y), new_metatile in sorted(CENTRAL_SOUTHERN_WATER.items()):
        index = y * WIDTH + x
        old_metatile = blocks[index] & 0x3FF
        assert old_metatile in EXPECTED_OLD, (x, y, hex(blocks[index]))
        blocks[index] = (blocks[index] & 0xFC00) | new_metatile
    MAP.write_bytes(struct.pack(f"<{WIDTH * HEIGHT}H", *blocks))
    print(
        "Installed the Pantanal checkpoint, western flood, northern waters "
        "18-cell eastern wetland, 12-cell southern lagoon and 24-cell central "
        "southern water; attributes preserved."
    )


if __name__ == "__main__":
    main()
