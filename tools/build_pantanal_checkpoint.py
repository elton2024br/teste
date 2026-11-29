"""Install Pantanal water features without moving campaign cells."""

from pathlib import Path
import struct


ROOT = Path(__file__).resolve().parents[1]
MAP = ROOT / "pokefirered/data/layouts/Route4/map.bin"
WIDTH = 108
HEIGHT = 20

GRASS_METATILE = 0x008
WATER_METATILE = 0x12B
WATER_RIGHT_EDGE = 0x12C
ISLAND_CELLS = {(x, y) for x in range(4, 8) for y in range(8, 11)}
WATER_CELLS = ({(3, y) for y in range(8, 11)}
               | {(8, y) for y in range(8, 11)})
NORTHERN_LAGOON = {
    (x, y): WATER_RIGHT_EDGE if x == 14 else WATER_METATILE
    for y in range(2, 6)
    for x in range(10, 15)
}
CAMPAIGN_CELLS = {(5, 8), (5, 9), (6, 9)}
EXPECTED_OLD = {
    0x00D, GRASS_METATILE, 0x0B7, 0x0D1, 0x0D9,
    WATER_METATILE, WATER_RIGHT_EDGE,
    0x048, 0x049, 0x04A, 0x04B,
    0x050, 0x051, 0x052, 0x053,
    0x058, 0x059, 0x05A, 0x05B,
    0x060, 0x061, 0x062,
    0x186, 0x187, 0x18F, 0x197, 0x19F,
}


def main():
    blocks = list(struct.unpack(f"<{WIDTH * HEIGHT}H", MAP.read_bytes()))
    assert CAMPAIGN_CELLS <= ISLAND_CELLS
    assert CAMPAIGN_CELLS.isdisjoint(NORTHERN_LAGOON)
    for x, y in sorted(ISLAND_CELLS | WATER_CELLS):
        index = y * WIDTH + x
        old_metatile = blocks[index] & 0x3FF
        assert old_metatile in EXPECTED_OLD, (x, y, hex(blocks[index]))
        new_metatile = GRASS_METATILE if (x, y) in ISLAND_CELLS else WATER_METATILE
        blocks[index] = (blocks[index] & 0xFC00) | new_metatile
    for (x, y), new_metatile in sorted(NORTHERN_LAGOON.items()):
        index = y * WIDTH + x
        old_metatile = blocks[index] & 0x3FF
        assert old_metatile in EXPECTED_OLD, (x, y, hex(blocks[index]))
        blocks[index] = (blocks[index] & 0xFC00) | new_metatile
    MAP.write_bytes(struct.pack(f"<{WIDTH * HEIGHT}H", *blocks))
    print(
        "Installed the Pantanal checkpoint and a 20-cell northern lagoon; "
        "attributes preserved."
    )


if __name__ == "__main__":
    main()
