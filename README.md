# Nano ROM Reader

Read and verify 28-pin 32KB ROMs (27C256 EPROMs and 23256 mask ROMs) with an
Arduino Nano and two 74HC595 shift registers.

Built to check the Marble Madness (Atari System 1) cartridge ROM **136033-403**
after the board's self-test reported `ROM at 020000 error U`. It works for any
chip with the standard 27C256 pinout.

## Files
| File | What it is |
|---|---|
| [`wiring-diagram.svg`](wiring-diagram.svg) | Colour-coded wiring diagram (open in a browser, hover to highlight) |
| [`WIRING.md`](WIRING.md) | Parts list, pinouts, wire-by-wire tables, how to read results |
| [`rom_reader/rom_reader.ino`](rom_reader/rom_reader.ino) | Arduino Nano sketch |
| [`read_rom.py`](read_rom.py) | PC script: probes enable levels, dumps the chip, compares to a reference file |

## Quick start
1. Wire it up per `WIRING.md` and upload the sketch (board: Arduino Nano).
2. `pip install pyserial`
3. `python read_rom.py COM5 probe`
4. `python read_rom.py COM5 read dump.bin --mode 100 --compare 136033.403`

Always unplug USB before inserting or removing a chip.

## Status
Not yet tested on real hardware. Verify the reader against a known-good chip
first (e.g. 136033-404) before trusting a result.
