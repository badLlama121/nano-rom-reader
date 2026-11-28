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

## Alternative: use an EPROM programmer instead
You'll need a programmer anyway if the chip turns out to be bad, and a
programmer can also **read** chips. That makes the Nano reader optional. It
needs about 40 jumper wires, while a programmer needs none.

### Recommended programmers
| Programmer | Approx. price | Notes |
|---|---|---|
| **XGecu T48** | $60–80 | Current go-to. Reads and burns 27C256/27C512. Windows software: Xgpro. |
| **XGecu TL866II Plus** | ~$50 | Older model, still fine for 27C256 if you find one. XGecu lists the T48 as its replacement. Works on Linux/Mac with the open-source [`minipro`](https://gitlab.com/DavidGriffith/minipro). |
| XGecu T56 | $150+ | Supports more chip types. Not needed here. |

**Where to buy a T48:** XGecu's own official stores (as listed on
[xgecu.com's dealer page](http://www.xgecu.com/en/TL866_Dealer.html)):
- [Amazon – XGecu store](https://www.amazon.com/xgecu)
- [eBay – XGecu official store](https://www.ebay.com/str/xgecuofficialstore)
- [AliExpress – XGecu official store](https://xgecu.aliexpress.com/)

27C256 and AT27C256R are on the [T48 supported-chip list](http://www.xgecu.com/MiniPro/T48_List.txt).
Cheap clone units exist, so buy from one of the stores above. Many T48
bundles come with a set of socket adapters, but you don't need them for
28-pin DIP chips.

### Replacement chips
- **AT27C256R** (one-time programmable): cheap and reliable for a permanent replacement.
- **Windowed 27C256**: reusable, but needs a UV eraser (~$20) to wipe it.
- **Winbond W27C512**: can be wiped electrically in the programmer, which helps while testing. Because it is a 64KB chip, write the 32KB image **twice** (fill both halves) so pin 1 (A15) doesn't matter.
- Avoid cheap "27C256" chips from marketplace sellers, since many are relabeled pulls. Buy new old stock from a distributor or a reputable seller.

### Reading and checking the chip with a programmer
1. In Xgpro choose **27C256** (any maker, e.g. AT27C256R) and click **Read**. Save the result as `403_dump.bin`.
2. Compare it with MAME's file:
   ```powershell
   fc.exe /b 403_dump.bin 136033.403
   ```
   `FC: no differences encountered` means the chip is good. Otherwise `fc` lists every byte that differs.
3. As with the Nano reader, read a known-good chip (136033-404) first to make sure the read itself works.

**Caveat for mask ROMs:** a programmer reads every chip with the standard
EPROM enable levels (pin 1 high, /CE and /OE low). The 136033-403 is a
23256-style mask ROM, and some of those use pin 1 or the enables differently.
If the programmer reads **all FF** or values that change between reads,
treat that as "could not read", not as proof the chip is bad. The Nano
reader's `probe` command tests every enable combination, which is the one
thing it can do that a programmer can't.

Before burning a replacement, also check that the cartridge socket takes a
27C256 directly. Some Atari boards need a jumper change for EPROMs. Then
burn `136033.403`, and verify the new chip by reading it back the same way.

## Status
Not yet tested on real hardware. Verify the reader against a known-good chip
first (e.g. 136033-404) before trusting a result.
