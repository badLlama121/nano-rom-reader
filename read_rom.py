#!/usr/bin/env python3
"""PC side of the Arduino Nano ROM reader.

Examples:
  python read_rom.py COM5 probe
  python read_rom.py COM5 read 403_dump.bin
  python read_rom.py COM5 read 403_dump.bin --compare 136033.403
  python read_rom.py COM5 read 403_dump.bin --mode 100 --compare 136033.403

On Mac/Linux the port looks like /dev/cu.usbserial-1410 or /dev/ttyUSB0.
Needs pyserial:  pip install pyserial
"""
import argparse
import hashlib
import sys
import time
import zlib

try:
    import serial
except ImportError:
    sys.exit("pyserial is missing. Install it with:  pip install pyserial")

ROM_SIZE = 32768


def open_port(port):
    s = serial.Serial(port, 115200, timeout=10)
    time.sleep(2.5)          # the Nano resets when the port opens
    s.reset_input_buffer()   # drop the startup banner
    return s


def do_probe(s):
    s.write(b"P\n")
    while True:
        line = s.readline().decode(errors="replace").rstrip()
        if not line:
            sys.exit("No answer from the Nano. Check the port and that the sketch is uploaded.")
        print(line)
        if line == "DONE":
            break
    print("\nUse the pin1/CE/OE digits of a 'LOOKS LIKE DATA' row as --mode, e.g. --mode 100.")
    print("For a normal 27C256 that should be 1 0 0.")


def read_once(s, mode):
    s.write(f"R{mode}\n".encode())
    data = bytearray()
    start = time.time()
    while len(data) < ROM_SIZE:
        chunk = s.read(ROM_SIZE - len(data))
        if not chunk:
            sys.exit(f"Timed out after {len(data)} of {ROM_SIZE} bytes.")
        data += chunk
        pct = 100 * len(data) // ROM_SIZE
        print(f"\r  reading... {pct:3d}%", end="", flush=True)
    print(f"\r  read {ROM_SIZE} bytes in {time.time() - start:.1f}s")
    return bytes(data)


def describe(data):
    crc = zlib.crc32(data) & 0xFFFFFFFF
    sha1 = hashlib.sha1(data).hexdigest()
    print(f"  CRC32: {crc:08x}")
    print(f"  SHA1 : {sha1}")
    if len(set(data)) == 1:
        print(f"  WARNING: every byte is {data[0]:02X}. The chip is probably not being enabled")
        print("  (try 'probe'), not seated, or not powered.")


def compare(data, ref_path):
    with open(ref_path, "rb") as f:
        ref = f.read()
    if len(ref) != len(data):
        print(f"\nReference file is {len(ref)} bytes, dump is {len(data)}. Wrong file?")
        n = min(len(ref), len(data))
    else:
        n = len(ref)
    diffs = [i for i in range(n) if ref[i] != data[i]]
    print(f"\nCompared with {ref_path}:")
    if not diffs:
        print("  MATCH - the chip's contents are correct.")
        return
    print(f"  MISMATCH - {len(diffs)} of {n} bytes differ.")
    for i in diffs[:10]:
        print(f"    address {i:04X}: expected {ref[i]:02X}  got {data[i]:02X}")
    # Which data bits are wrong? One bit always wrong usually means a
    # wiring/socket problem on that data line, not a bad chip.
    bit_errors = [0] * 8
    for i in diffs:
        x = ref[i] ^ data[i]
        for b in range(8):
            if x & (1 << b):
                bit_errors[b] += 1
    print("  wrong bits per data line: " +
          "  ".join(f"D{b}:{bit_errors[b]}" for b in range(8)))
    bad_lines = [b for b in range(8) if bit_errors[b]]
    if len(bad_lines) == 1 and bit_errors[bad_lines[0]] > len(diffs) * 0.9:
        print(f"  Only D{bad_lines[0]} is wrong: check that wire (ROM pin "
              f"{[11,12,13,15,16,17,18,19][bad_lines[0]]}) before blaming the chip.")


def main():
    p = argparse.ArgumentParser(description="Arduino Nano ROM reader")
    p.add_argument("port", help="serial port, e.g. COM5 or /dev/ttyUSB0")
    p.add_argument("action", choices=["probe", "read"])
    p.add_argument("outfile", nargs="?", help="where to save the dump (read only)")
    p.add_argument("--mode", default="100",
                   help="pin1/CE/OE levels from probe (default 100)")
    p.add_argument("--compare", help="known-good ROM file to compare against")
    args = p.parse_args()

    s = open_port(args.port)
    if args.action == "probe":
        do_probe(s)
        return
    if not args.outfile:
        sys.exit("Give a file name to save the dump to.")
    if len(args.mode) != 3 or any(c not in "01" for c in args.mode):
        sys.exit("--mode must be three 0/1 digits, e.g. 100")

    print("Read 1:")
    data = read_once(s, args.mode)
    print("Read 2 (checking the wiring gives the same result twice):")
    data2 = read_once(s, args.mode)
    if data != data2:
        n = sum(1 for a, b in zip(data, data2) if a != b)
        print(f"  WARNING: the two reads differ in {n} bytes. Loose wire or bad "
              "breadboard contact. Fix that before trusting the result.")
    with open(args.outfile, "wb") as f:
        f.write(data)
    print(f"Saved to {args.outfile}")
    describe(data)
    if args.compare:
        compare(data, args.compare)


if __name__ == "__main__":
    main()
