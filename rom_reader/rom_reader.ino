/*
  Arduino Nano ROM reader for 28-pin 32KB ROMs
  (27C256 EPROMs and 23256-style mask ROMs, e.g. Marble Madness 136033-403)

  Wiring: see WIRING.md
  Serial: 115200 baud. Commands (end with newline):
    P       -> probe: tries every pin 1 / CE / OE level combination and
               reports which one makes the chip output real data
    Rxyz    -> read all 32768 bytes as raw binary.
               x = level for ROM pin 1, y = level for /CE (pin 20),
               z = level for /OE (pin 22). Normal EPROM: R100
  Use read_rom.py on the PC instead of typing commands by hand.
*/

const uint8_t DATA_PINS[8] = {2, 3, 4, 5, 6, 7, 8, 9};  // ROM D0..D7
const uint8_t SR_DATA  = 10;   // 74HC595 #1 pin 14 (SER)
const uint8_t SR_CLK   = 11;   // both 74HC595 pin 11 (SRCLK)
const uint8_t SR_LATCH = 12;   // both 74HC595 pin 12 (RCLK)
const uint8_t PIN_CE   = A0;   // ROM pin 20
const uint8_t PIN_OE   = A1;   // ROM pin 22
const uint8_t PIN_P1   = A2;   // ROM pin 1

const uint16_t ROM_SIZE = 32768;

void setAddress(uint16_t addr) {
  // High byte goes out first so it ends up in the second (chained) 595.
  shiftOut(SR_DATA, SR_CLK, MSBFIRST, (addr >> 8) & 0x7F);
  shiftOut(SR_DATA, SR_CLK, MSBFIRST, addr & 0xFF);
  digitalWrite(SR_LATCH, HIGH);
  digitalWrite(SR_LATCH, LOW);
}

uint8_t readData() {
  uint8_t v = 0;
  for (uint8_t i = 0; i < 8; i++) {
    if (digitalRead(DATA_PINS[i])) v |= (1 << i);
  }
  return v;
}

uint8_t readByte(uint16_t addr) {
  setAddress(addr);
  delayMicroseconds(3);  // far longer than any ROM's access time
  return readData();
}

void setControl(bool p1, bool ce, bool oe) {
  digitalWrite(PIN_P1, p1 ? HIGH : LOW);
  digitalWrite(PIN_CE, ce ? HIGH : LOW);
  digitalWrite(PIN_OE, oe ? HIGH : LOW);
  delayMicroseconds(10);
}

void disableChip() { setControl(true, true, true); }

void probe() {
  Serial.println(F("pin1 CE OE | distinct unstable allFF | verdict"));
  for (uint8_t c = 0; c < 8; c++) {
    bool p1 = c & 4, ce = c & 2, oe = c & 1;
    setControl(p1, ce, oe);
    bool seen[256];
    memset(seen, 0, sizeof(seen));
    uint16_t distinct = 0, unstable = 0;
    bool allFF = true;
    for (uint16_t i = 0; i < 256; i++) {
      uint16_t a = i * 128 + (i % 128);  // spread across the whole chip
      uint8_t v1 = readByte(a);
      uint8_t v2 = readByte(a);
      if (v1 != v2) unstable++;
      if (v1 != 0xFF) allFF = false;
      if (!seen[v1]) { seen[v1] = true; distinct++; }
    }
    char line[64];
    snprintf(line, sizeof(line), "  %d   %d  %d  |   %3u      %3u     %s  | %s",
             p1, ce, oe, distinct, unstable, allFF ? "yes" : "no ",
             (distinct > 8 && unstable == 0) ? "LOOKS LIKE DATA" : "-");
    Serial.println(line);
  }
  disableChip();
  Serial.println(F("DONE"));
}

void readAll(bool p1, bool ce, bool oe) {
  setControl(p1, ce, oe);
  for (uint32_t a = 0; a < ROM_SIZE; a++) {
    Serial.write(readByte((uint16_t)a));
  }
  Serial.flush();
  disableChip();
}

void setup() {
  for (uint8_t i = 0; i < 8; i++) pinMode(DATA_PINS[i], INPUT_PULLUP);
  pinMode(SR_DATA, OUTPUT);
  pinMode(SR_CLK, OUTPUT);
  pinMode(SR_LATCH, OUTPUT);
  pinMode(PIN_CE, OUTPUT);
  pinMode(PIN_OE, OUTPUT);
  pinMode(PIN_P1, OUTPUT);
  digitalWrite(SR_CLK, LOW);
  digitalWrite(SR_LATCH, LOW);
  disableChip();
  setAddress(0);
  Serial.begin(115200);
  Serial.println(F("ROM reader ready. Commands: P = probe, R100 = read"));
}

void loop() {
  if (!Serial.available()) return;
  String cmd = Serial.readStringUntil('\n');
  cmd.trim();
  if (cmd == "P") {
    probe();
  } else if (cmd.length() == 4 && cmd[0] == 'R') {
    readAll(cmd[1] == '1', cmd[2] == '1', cmd[3] == '1');
  } else if (cmd.length() > 0) {
    Serial.println(F("Unknown command. Use P or Rxyz (e.g. R100)."));
  }
}
