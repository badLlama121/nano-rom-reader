# Arduino Nano ROM Reader – Wiring and Use

Reads 28-pin 32KB ROMs (27C256 EPROMs, 23256 mask ROMs) such as the
Marble Madness **136033-403** chip, and checks the contents against the MAME file.

![Wiring diagram](wiring-diagram.svg)

Open `wiring-diagram.svg` in a browser and hover a wire to highlight it.

## Parts
- Arduino Nano (clone is fine)
- 2 × **74HC595** shift registers
- 1 × 28-pin **ZIF socket** (recommended) or a spot on the breadboard
- 3 × 0.1µF capacitors (one per chip, across 5V and GND – optional but helps)
- Breadboard and jumper wires, USB cable

## ROM pinout (27C256 / 23256), notch at the top

```
            notch
        ┌─────U─────┐
  pin1  │ 1      28 │ VCC (+5V)
   A12  │ 2      27 │ A14
    A7  │ 3      26 │ A13
    A6  │ 4      25 │ A8
    A5  │ 5      24 │ A9
    A4  │ 6      23 │ A11
    A3  │ 7      22 │ /OE
    A2  │ 8      21 │ A10
    A1  │ 9      20 │ /CE
    A0  │10      19 │ D7
    D0  │11      18 │ D6
    D1  │12      17 │ D5
    D2  │13      16 │ D4
   GND  │14      15 │ D3
        └───────────┘
```

## 74HC595 pinout (notch at the top)

```
        ┌────U────┐
   Q1   │ 1    16 │ VCC
   Q2   │ 2    15 │ Q0
   Q3   │ 3    14 │ SER
   Q4   │ 4    13 │ /OE
   Q5   │ 5    12 │ RCLK
   Q6   │ 6    11 │ SRCLK
   Q7   │ 7    10 │ /SRCLR
   GND  │ 8     9 │ Q7' (serial out)
        └─────────┘
```

## Power
| From | To |
|---|---|
| Nano **5V** | ROM pin 28, both 595 pin 16, both 595 pin 10 |
| Nano **GND** | ROM pin 14, both 595 pin 8, both 595 pin 13 |

## Nano → ROM (data and control)
| Nano pin | ROM pin | Signal |
|---|---|---|
| D2 | 11 | D0 |
| D3 | 12 | D1 |
| D4 | 13 | D2 |
| D5 | 15 | D3 |
| D6 | 16 | D4 |
| D7 | 17 | D5 |
| D8 | 18 | D6 |
| D9 | 19 | D7 |
| A0 | 20 | /CE |
| A1 | 22 | /OE |
| A2 | 1 | pin 1 (VPP on EPROMs, sometimes a select on mask ROMs) |

## Nano → shift registers
| Nano pin | Goes to |
|---|---|
| D10 | 595 **#1** pin 14 (SER) |
| D11 | **both** 595s pin 11 (SRCLK) |
| D12 | **both** 595s pin 12 (RCLK) |
| – | 595 #1 pin 9 (Q7') → 595 **#2** pin 14 (SER) |

## Shift registers → ROM address lines
| 595 #1 | ROM pin | | 595 #2 | ROM pin |
|---|---|---|---|---|
| Q0 (pin 15) | 10 (A0) | | Q0 (pin 15) | 25 (A8) |
| Q1 (pin 1) | 9 (A1) | | Q1 (pin 1) | 24 (A9) |
| Q2 (pin 2) | 8 (A2) | | Q2 (pin 2) | 21 (A10) |
| Q3 (pin 3) | 7 (A3) | | Q3 (pin 3) | 23 (A11) |
| Q4 (pin 4) | 6 (A4) | | Q4 (pin 4) | 2 (A12) |
| Q5 (pin 5) | 5 (A5) | | Q5 (pin 5) | 26 (A13) |
| Q6 (pin 6) | 4 (A6) | | Q6 (pin 6) | 27 (A14) |
| Q7 (pin 7) | 3 (A7) | | Q7 (pin 7) | not connected |

## Using it
1. Open `rom_reader/rom_reader.ino` in the Arduino IDE. Board: **Arduino Nano**.
   Clones often need Processor: **ATmega328P (Old Bootloader)** and the CH340 USB driver. Upload it.
2. On the PC: `pip install pyserial`
3. **Only insert or remove the ROM with the USB cable unplugged.** Notch the right way round.
4. **Test the reader with a good chip first.** 136033-404 passed the self-test, so read it
   and compare it with MAME's `136033.404`. If that matches, the reader works.
5. Find the right enable settings:
   `python read_rom.py COM5 probe`
   Pick a row that says **LOOKS LIKE DATA** (normally `1 0 0`).
6. Read and compare the suspect chip:
   `python read_rom.py COM5 read 403_dump.bin --mode 100 --compare 136033.403`

The comparison files come from MAME's **`marble2`** ROM set (`marble2.zip`, or inside
`marble.zip` if your set is merged). `mame -listroms marble2` shows the expected CRC32/SHA1,
and the README lists them too. The 403 has SHA1 `6e4aa9721b5fd4385422c146a84a5e271124abcb`.

## Reading the result
- **MATCH** → the chip is good. The problem is the cartridge socket, its pins, or a trace/buffer chip.
- **Mismatch spread across many bits** → the chip is bad. Replace it with a 27C256 programmed with `136033.403`.
- **Only one data line wrong** → most likely a loose jumper on that line, not the chip.
- **Every byte FF** → the chip isn't being enabled or powered. Run `probe` and re-check pins 1, 14, 20, 22, 28.
- **Read 1 and read 2 differ** → loose breadboard connection.
