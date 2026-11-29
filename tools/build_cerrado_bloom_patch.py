"""Add sparse flowering patches beside the Campo Cerrado mission.

The cells stay left of the agent and away from the short campaign corridor to
the Caatinga trigger. Existing elevation/collision attributes are preserved.
"""

from pathlib import Path
import struct


ROOT = Path(__file__).resolve().parents[1]
MAP = ROOT / "pokefirered/data/layouts/Route2/map.bin"
WIDTH = 24
HEIGHT = 80

FLOWER_METATILE = 0x004
FLOWER_CELLS = {(7, 67), (10, 67), (6, 71), (8, 71)}
CAMPAIGN_CELLS = {(11, 70), (11, 71), (10, 71), (10, 70), (10, 69)}
EXPECTED_OLD = {0x0D4, FLOWER_METATILE}


def main():
    blocks = list(struct.unpack(f"<{WIDTH * HEIGHT}H", MAP.read_bytes()))
    assert FLOWER_CELLS.isdisjoint(CAMPAIGN_CELLS)
    for x, y in sorted(FLOWER_CELLS):
        index = y * WIDTH + x
        old_metatile = blocks[index] & 0x3FF
        assert old_metatile in EXPECTED_OLD, (x, y, hex(blocks[index]))
        blocks[index] = (blocks[index] & 0xFC00) | FLOWER_METATILE
    MAP.write_bytes(struct.pack(f"<{WIDTH * HEIGHT}H", *blocks))
    print("Installed four flowering Campo Cerrado cells; attributes preserved.")


if __name__ == "__main__":
    main()
