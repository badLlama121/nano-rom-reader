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

### T48 checklist: from unboxing to a fixed board

**1. Set it up**
- Download **Xgpro** only from [xgecu.com/EN/download.html](http://www.xgecu.com/EN/download.html). Third-party copies sometimes contain malware or modified firmware. The installer also installs the USB driver.
- Plug the T48 in and start Xgpro. If it offers a firmware update, accept it.
- Run the self test (Tools menu). It checks the socket pins and voltages before you trust any reads.

**2. Get the reference files ready**
- `136033.403` and `136033.404` belong to MAME's **`marble2`** set (Marble Madness set 2), not the main `marble` set. They're in `marble2.zip`, or inside `marble.zip` if your ROM set is "merged".
- Check the files, and later your dumps, against the checksums from MAME's [`atarisy1.cpp`](https://github.com/mamedev/mame/blob/master/src/mame/atari/atarisy1.cpp):

  | File | Size | CRC32 | SHA1 |
  |---|---|---|---|
  | `136033.401` | 32KB | `ecfc25a2` | `45d98bea8d6bed5ecdcde1049c3a3f6e0fa6ee4c` |
  | `136033.402` | 32KB | `7ce9bf53` | `0a5761d4856cd055e8a58b36276945e06c01d08d` |
  | `136033.403` | 32KB | `dafee7a2` | `6e4aa9721b5fd4385422c146a84a5e271124abcb` |
  | `136033.404` | 32KB | `b59ffcf6` | `814d4c9d8112708abcab64a05ca62d3566ccc67e` |

  These are the four set 2 program chips. While the programmer is out, back
  up all four in the order **404, 401, 402, 403**. The first three passed the
  self-test, so if they match, the programmer is reading correctly before you
  get to the suspect 403. The 403 holds the even (upper) bytes at 0x20000,
  which is why the self-test reports `ROM at 020000 error U`.

  ```powershell
  Get-FileHash 136033.403 -Algorithm SHA1
  ```
- **Confirm your cartridge is set 2** (this one is: it has 401 and 402): the other program chips should be labelled 136033-**401** and **402**. Set 3 also uses a 403 but pairs it with a **204** instead of a 404, while sets 1 and 4 use eight smaller program chips.

**3. Test the programmer on the good chip (136033-404)**
- In Xgpro, select **AT27C256R @DIP28** (or any 27C256 @DIP28).
- Xgpro shows where the chip sits in the ZIF socket. Follow that picture, because chips usually go at one end of the socket, not centred.
- **Read**, then save the result as `404_dump.bin`. Compare it with the reference:
  ```powershell
  fc.exe /b 404_dump.bin 136033.404
  ```
- `FC: no differences encountered` means the T48 reads this kind of chip correctly. Read it twice. If the two reads differ, the programmer isn't reading this chip reliably.

**4. Read the suspect chip (136033-403)**

Do the same thing and compare with `136033.403`. Xgpro can also do it in one
step: open `136033.403` into its buffer, then press **Verify** with the chip
in the socket.

| Result | Meaning |
|---|---|
| **Exact match** | The chip is good. Look at the cartridge connector, its pins, and the buffer chips instead. Clean the edge connector and reseat the chip. |
| **Many scattered differences** | The chip is bad. Burn a replacement (step 5). |
| **All `FF`, or values that change between reads** | The T48 probably can't read this mask ROM. See the caveat below. That isn't proof the chip is bad. |

**Caveat for mask ROMs:** a programmer reads every chip with the standard
EPROM enable levels (pin 1 high, /CE and /OE low). The 136033-403 is a
23256-style mask ROM, and some of those use pin 1 or the enables differently.
If step 3 worked on the -404 but the -403 reads as junk, that points more
toward the chip. To be sure, use the Nano reader's `probe` command, which
tries every enable combination.

**5. If the chip is bad: burn a replacement**
- Order **AT27C256R-70PU** (see [Parts](#parts) for links). Get 3–4, because they can only be programmed once.
- This cartridge's OP1/OP2 jumpers select the chip size (256 = 32KB), not mask ROM vs EPROM, so a 27C256 should drop straight into the 403 socket with the jumper left on **256**. To be certain, check that the socket's pin 1 measures about 5V with the board running.
- Load `136033.403`, then **Program**. Xgpro verifies the chip automatically afterwards.
- Install it with the machine off, with the notch matching the old chip.

**6. Before you power the board back up**
- Measure 5V at the board, across a logic chip's power pins, not at the supply. Aim for 5.0–5.1V.
- The supply was once set to 6.8V. If the self-test error changes or new ones appear, that may have damaged other chips too.

## This cartridge (Marble Madness set 2)
Findings from photos of the board:
- All four program chips are original VTI **23256** mask ROMs (1985), in sockets. Upper row: **401** (10K), **403** (20K, beside C42). Lower row: **402** (10K), **404** (20K).
- **OP1** and **OP2** are 2-pin jumper blocks marked **256 / 128**, which select 32KB or 16KB chips. Both should be on **256** for these chips.
- **The OP2 jumper (beside the 403) is cracked, chipped and tilted**, with pins showing underneath. OP1 (beside the 401) sits flat and intact. A poorly seated OP2 could leave the 403's top address line floating, which would look exactly like a bad chip.

**Try this before replacing the chip** (machine off):
1. Note which pins the OP2 jumpers are on (they should match OP1), then pull them.
2. Straighten any bent header pins gently, and fit new 2.54mm jumpers, pressed fully down.
3. Pull the 403, clean its legs and the socket with contact cleaner, and reseat it with the notch the same way.
4. Check 5V at the board, then run the self-test. If `ROM at 020000 error U` is gone, the chip was fine.

### Results so far (T48 + Xgpro)
- **402, 403 and 404 read as exact matches** for MAME's `marble2` SHA1s. The 403's data is intact.
- **The 401** fails Xgpro's Pin Detect on **pin 7** (A3), and a forced read doesn't match. Clean leg 7 and re-read it with Pin Detect passing before drawing any conclusion.
- **OP2 continuity:** 403 pin 27 beeps steadily to 401 pin 27 (unpowered), so OP2 does carry A14 to the 403.

### Troubleshooting: "no cartridge" plus ROM errors
The self-test shows **many** errors after `ROM at 020000 error U`, together
with a **"no cartridge"** error, and the game **worked until recently**. With
good chip data, that points to the main board **not seeing the cartridge at
all**, not a bad ROM. If the main board can't read the cartridge, every ROM
check fails, and 020000 was probably just the first one shown. (Exactly how
the System 1 BIOS decides "no cartridge" isn't confirmed. It may read a value
from the cartridge's ROMs, or use a "cartridge present" pin on the edge
connector.)

Most likely first:

| # | Possible cause | Why it fits | How to check |
|---|---|---|---|
| 1 | **Cartridge not making contact in its slot** | The most common cause of a sudden "no cartridge", and it would knock out every ROM at once. | Clean the gold fingers with isopropyl alcohol (or a pencil eraser if tarnished). Inspect the main board's slot contacts for bent, burnt or sunken springs. Seat the cartridge firmly and straight. |
| 2 | **Cracked solder joints on the main board's cartridge connector** | Inserting and removing cartridges stresses them; a cracked joint works for years, then suddenly doesn't. | Inspect the connector's joints on the back of the main board with a bright light and magnifier. With it running, gently flex the cartridge or press on the connector and watch whether the errors change. |
| 3 | **No power reaching the cartridge** | Dead 5V or ground pins, or a failed regulator on the cartridge, make the whole cartridge disappear. | **Decisive test:** with the cartridge in and running, measure the 403's **pin 28 (+5V) to pin 14 (GND)**. About 5V clears it; 0V or low means you've found it. Also read the part number on **VR1A** and measure the outputs of VR1A and VR1B (LM7905, −5V). |
| 4 | **Low or noisy 5V at the board** | The supply may have been turned up to 6.8V because the board was already acting up. At 5.0V it may now get well under 5V. | Measure 5V at the supply, the main board and the cartridge while running. Then set the meter to **AC volts** on the 5V rail: a few millivolts to tens of millivolts is fine; hundreds means the supply is failing. |
| 5 | **Damaged main-board bus buffer or decoder chips** | They sit between the processor and the cartridge slot. The 6.8V was near their 7V limit. If one died, the cartridge disappears even though it's fine. | Needs the System 1 schematic and a logic probe or oscilloscope. Do this only after #1–4. |
| 6 | **Damaged chips on the cartridge side** | Same idea, for buffer, decoder or other logic on the cartridge. | Try another System 1 cartridge in this main board. Works means the fault is on this cartridge; same errors means the main board. |
| 7 | **Slapstic security chip** | It controls part of the cartridge's ROM space and might affect how the BIOS sees the cartridge. Least certain. | Check it's fully seated, with no bent legs. Don't pull it to experiment. |
| 8 | **Changes made while reading the chips** | Didn't cause the original errors, but would add new ones. | Before powering up: all four notches face the same way as before, no legs folded under, each chip in its own socket. |

**Questions that narrow it down fast**
- What happened just before it stopped working: moved, cleaned, cartridge pulled? Did it stop suddenly, or get flaky first?
- Who set the supply to 6.8V, and why? Was it that high while the game still worked?
- Does the self-test show the same errors on every power-up? Errors that change point to contacts or power.
- Do the ROM errors include both **U** and **L**? Both means the whole cartridge is unreadable.
- Record a **phone video** of the whole self-test, since the errors flash by.

**Suggested order:** #8, then #3, then #1 and #4, then #2, then #6, then #5.
#1–4 only need a meter, contact cleaner and a bright light.

### Parts
| Part | What to order | Where |
|---|---|---|
| Replacement ROM | **Microchip AT27C256R-70PU** (DIP-28, 70ns, one-time programmable). **-45PU** also works; avoid **-JU** (PLCC, won't fit). Get 3–4. | [Microchip store](https://www.microchip.com/en-us/product/AT27C256R) (about $2.60), [Mouser](https://www.mouser.com/c/?q=AT27C256R-70PU), [DigiKey](https://www.digikey.com/en/products/result?keywords=AT27C256R-70PU) |
| Jumpers | 2-pin jumpers, **2.54mm (0.1")**. Get 6–8 to redo OP1 and OP2 with spares. | [SparkFun PRT-09044](https://www.sparkfun.com/products/9044) ($0.10 each), or any "2.54mm jumper shunt" pack |

Check the OP2 pins are 2.54mm apart before ordering jumpers (about 5mm across 3 pins).
The cartridge is already socketed, so no chip socket is needed.

## Status
Not yet tested on real hardware. Verify the reader against a known-good chip
first (e.g. 136033-404) before trusting a result.
