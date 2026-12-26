// Nano ESP32 + XY-017, Omer 6-channel RGBW spotlight bench test.
// D8 (GPIO17) -> module TTL input; 3.3 V and GND.
// USB Serial Monitor: 115200, New Line.
// Command: spot <start address> <red> <green> <blue> <white> (0..255)
// Example: spot 1 0 0 0 80. Mode=255 (manual), FX=0 (steady).
#include <Arduino.h>
#include <driver/uart.h>

constexpr uart_port_t DMX = UART_NUM_2;
constexpr int TX_PIN = 17;
uint8_t slots[513] = {};
char input[64];
size_t used = 0;
bool overflow = false;
int activeAddress = 1;

void fail(const char *reason) {
  while (true) {
    Serial.println(reason);
    delay(1000);
  }
}
void check(esp_err_t result) {
  if (result != ESP_OK) fail("DMX UART error; sending stopped.");
}
void printHelp() {
  Serial.println("OMER RGBW DMX v2");
  Serial.println("spot <address> <red> <green> <blue> <white>; off; help");
  Serial.println("Example: spot 1 0 0 0 80");
}
void setSpot(int address, int r, int g, int b, int w) {
  // Single fixture test: clear previous slots and set the six slots atomically.
  memset(slots, 0, sizeof(slots));
  slots[address] = 255;       // Manual mode, NOT a master dimmer.
  slots[address + 1] = uint8_t(r);
  slots[address + 2] = uint8_t(g);
  slots[address + 3] = uint8_t(b);
  slots[address + 4] = uint8_t(w);
  slots[address + 5] = 0;     // No effects / strobe.
  activeAddress = address;
}
void acknowledgeSpot() {
  Serial.printf("SPOT %d %d %d %d %d\n", activeAddress,
    slots[activeAddress + 1], slots[activeAddress + 2],
    slots[activeAddress + 3], slots[activeAddress + 4]);
}
void setup() {
  Serial.begin(115200);
  setSpot(1, 0, 0, 0, 0);
  uart_config_t config = {};
  config.baud_rate = 250000;
  config.data_bits = UART_DATA_8_BITS;
  config.parity = UART_PARITY_DISABLE;
  config.stop_bits = UART_STOP_BITS_2;
  config.flow_ctrl = UART_HW_FLOWCTRL_DISABLE;
  config.source_clk = UART_SCLK_APB;
  check(uart_driver_install(DMX, 1024, 0, 0, nullptr, 0));
  check(uart_param_config(DMX, &config));
  check(uart_set_pin(DMX, TX_PIN, UART_PIN_NO_CHANGE, UART_PIN_NO_CHANGE, UART_PIN_NO_CHANGE));
  printHelp();
}
bool byteValue(int x) { return x >= 0 && x <= 255; }
void readCommands() {
  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\r') continue;
    if (c != '\n') {
      if (used < sizeof(input) - 1 && !overflow) input[used++] = c;
      else overflow = true;
      continue;
    }
    input[used] = '\0';
    if (overflow) Serial.println("Command too long.");
    else if (!strcmp(input, "off")) {
      setSpot(activeAddress, 0, 0, 0, 0);
      acknowledgeSpot();
    } else if (!strcmp(input, "help")) {
      printHelp();
    } else if (used) {
      int a, r, g, b, w;
      char extra;
      if (sscanf(input, "spot %d %d %d %d %d %c", &a, &r, &g, &b, &w, &extra) == 5
          && a >= 1 && a <= 507 && byteValue(r) && byteValue(g) && byteValue(b) && byteValue(w)) {
        setSpot(a, r, g, b, w);
        acknowledgeSpot();
      } else if (sscanf(input, "%d %d %c", &a, &r, &extra) == 2
          && a >= 1 && a <= 512 && byteValue(r)) {
        // Raw testing command for Serial Monitor; use spot for the actual fixture.
        slots[a] = uint8_t(r);
        Serial.printf("Channel %d = %d\n", a, r);
      } else Serial.println("Invalid command. Type help.");
    }
    used = 0;
    overflow = false;
  }
}
void sendDmx() {
  check(uart_wait_tx_done(DMX, pdMS_TO_TICKS(50)));
  check(uart_set_line_inverse(DMX, UART_SIGNAL_TXD_INV));
  delayMicroseconds(150);  // DMX BREAK
  check(uart_set_line_inverse(DMX, 0));
  delayMicroseconds(12);   // XY-017: short MAB per Omer spotlight reference.
  if (uart_write_bytes(DMX, slots, sizeof(slots)) != sizeof(slots))
    fail("DMX write failed; sending stopped.");
}
void loop() {
  readCommands();
  static uint32_t last = 0;
  if (millis() - last >= 40) {  // ~25 Hz per fixture reference.
    last = millis();
    sendDmx();
  }
}

