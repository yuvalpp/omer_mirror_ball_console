# חיווט וקוד DMX עובד — Nano ESP32 + XY-017

**פרויקט:** Omer Mirror Ball Console  
**עדכון:** 28.12.2026  
**סטטוס:** בדיקת פנס RGBW יחיד בגרסת הקושחה v2. לאחר הלחמת החיווט, יובל אישר שהכול עובד. אין צורך לשנות את הקוד כדי להשתמש בחיווט הזה.

## 1. רכיבים

- Arduino Nano ESP32, מוזן ומחובר למחשב באמצעות USB.
- ממיר TTL/UART ל־RS-485, דגם XY-017.
- כבל DMX בעל מחבר XLR שלושה פינים (נרכש ב-AliExpress).
- פנס RGBW בעל שישה ערוצי DMX, מוגדר לכתובת **A001**.

## 2. חיווט Nano ESP32 לממיר XY-017

| פין ב-Nano ESP32 | פין ב-XY-017 | תפקיד |
|---|---|---|
| **D8 (GPIO17)** | **RXD / כניסת TTL** | אות DMX מה-UART של ה-ESP32 |
| 3V3 | VCC | הזנת 3.3V |
| GND | GND | אדמה משותפת |
| — | TXD / יציאת TTL | לא נדרש בבדיקה זו; המערכת משדרת בלבד |

**הערה:** GPIO17 הוא המספר הפיזי של ה-GPIO שאליו ממופה D8. הקוד משתמש ב-GPIO17 באמצעות ESP-IDF. במודולים שונים סימוני TXD/RXD עשויים להיות מנקודת מבט שונה; יש לוודא ש-D8 מחובר לכניסת השידור של הממיר. אין להזין 5V לפיני ה-GPIO של ה-Nano ESP32.

## 3. חיווט XY-017 לכבל DMX

| צבע החוט בכבל שנבדק | מסוף בממיר | פין XLR תקני |
|---|---|---|
| לבן | **A+ (Data+)** | 3 |
| אדום | **B− (Data−)** | 2 |
| צהוב | **GND / Signal Common (משוער)** | 1 — יש לאמת רציפות |

צבעי החוטים אינם תקן אוניברסלי. הלבן והאדום הם החיווט שדווח בבדיקה שעבדה; שיוך הצהוב לאדמה עדיין לא אומת במדידת רציפות. יש למדוד עם כבל מנותק ממתח ולוודא את מספרי הפינים לפני חיבור הצהוב. לא לחבר את A/B לאדמה.

```text
 Arduino Nano ESP32           XY-017
 D8 / GPIO17 TX ────────────► RXD/input
 3V3            ───────────── VCC
 GND            ───────────── GND
 USB to PC                    TXD: NC

 XY-017           Wire         DMX XLR 3-pin
 A+  ──────────── white ────── pin 3 (+)
 B-  ──────────── red   ────── pin 2 (-)
 GND ──────────── yellow ───── pin 1 (*)
 (*) Verify continuity before connecting yellow as signal common.
```

**חיבור לפנס:** בדרך כלל מחברים לשקע DMX IN. בפנס הספציפי שלנו, העבודה בפועל הצליחה דווקא דרך שקע **DMX OUT**, בכתובת A001. הסיבה לכך לא אומתה; ייתכן שהשקעים מחוברים במקביל או שקיימת בעיה במחבר IN. אין להסיק מכך שזהו החיבור הנכון לכל פנס.

## 4. הקוד והפרמטרים שעבדו

קובץ המקור: [`NanoESP32_XY017_DMX_Test.ino`](https://github.com/yuvalpp/omer_mirror_ball_console/blob/main/examples/NanoESP32_XY017_DMX_Test/NanoESP32_XY017_DMX_Test.ino).  
הגרסה שפורסמה ב-GitHub: [NanoESP32_XY017_DMX_Test](https://github.com/yuvalpp/omer_mirror_ball_console/tree/main/examples/NanoESP32_XY017_DMX_Test).

| פרמטר | ערך |
|---|---|
| UART | UART2, GPIO17 (D8) |
| תקשורת DMX | 250,000 baud, 8N2 |
| Start Code | 0 |
| גודל מסגרת | 513 בתים (Start Code + 512 ערוצים) |
| BREAK | 150µs בקוד |
| Mark After Break | 12µs בקוד |
| מחזור שידור | 40ms, כ-25Hz |
| USB Serial | 115200 baud, New Line |

בבדיקה הקודמת נמדדו ב-D8 בקירוב BREAK של 154µs, MAB של 16µs, רמות 0–3.3V וביט של 4µs. אלה מדידות קודמות בצד TTL, לא בדיקת RS-485 דיפרנציאלית תחת עומס לאחר ההלחמה.

### מפת הערוצים של הפנס בכתובת A001

| ערוץ | תפקיד | ערך |
|---|---|---|
| CH1 | מצב עבודה | 255 = Manual |
| CH2 | אדום | 0–255 |
| CH3 | ירוק | 0–255 |
| CH4 | כחול | 0–255 |
| CH5 | לבן | 0–255 |
| CH6 | אפקטים | 0 = אור קבוע |

כיבוי תקין הוא CH1=255, CH2–CH5=0, CH6=0. אין צורך לאפס את CH1, משום שזהו ערוץ מצב ולא דימר ראשי.

## 5. צריבה והפעלה

1. פותחים את קובץ ה-INO ב-Arduino IDE ובוחרים Arduino Nano ESP32.
2. בוחרים את פורט ה-USB (במחשב של יובל נבדק COM3) וצורבים ב-Upload. אם הגרסה v2 כבר צרובה, אין צורך לצרוב שוב.
3. מגדירים בפנס A001 ומצב DMX.
4. סוגרים את ה-Serial Monitor ומפעילים `pc/DmxConsole/DmxConsole.exe` (או `Start-DMX.cmd` לקומפילציה והפעלה ב-Windows).
5. בוחרים COM3 (או את הפורט שמופיע במחשב), כתובת 1 ולוחצים Connect. הכלי שולח פקודת כיבוי במצב ידני בתחילת החיבור.
6. בודקים Red, Green, Blue, White ולבסוף ALL OFF. הסליידרים מאפשרים שינוי עוצמה 0–255 בכל ערוץ צבע בנפרד.

### בדיקה חלופית באמצעות Arduino Serial Monitor

פתחו את ה-Serial Monitor ב-115200 baud ובחרו New Line. רק תוכנה אחת צריכה להחזיק את הפורט בכל רגע.

| פקודה | תוצאה צפויה |
|---|---|
| `help` | הצגת גרסה ופקודות |
| `spot 1 96 0 0 0` | אדום |
| `spot 1 0 96 0 0` | ירוק |
| `spot 1 0 0 96 0` | כחול |
| `spot 1 0 0 0 96` | לבן |
| `off` | כיבוי |

תשובה כגון `SPOT 1 96 0 0 0` מאשרת שהפקודה התקבלה ב-Nano — לא בהכרח שהפנס קיבל אותה. את יציאת האור מאמתים בפועל. לחצו ALL OFF לפני ניתוק הכלי, משום שסגירת התוכנה לבדה אינה שולחת כיבוי.

## 6. איתור תקלה לאחר הלחמה

1. כשה-USB מחובר, מודדים עם DVM ישירות ב-XY-017 בין VCC ל-GND: צפוי כ-3.3V.
2. מנתקים USB וכבל DMX לפני מדידות רציפות; בודקים D8 עד כניסת TTL, 3V3 עד VCC, ו-GND עד GND. בודקים את הלבן עד A+ ואת האדום עד B−, ואת הצהוב עד פין XLR 1 (טרם אומת).
3. בודקים שאין קצר VCC–GND, בין A ל-B או בין קווי הנתונים ל-GND; יש להתחשב בנגדי סיום וביאס קיימים (התנגדות סופית אינה בהכרח קצר).
4. אם ה-Nano מאשר פקודות אך אין אור, בודקים כתובת A001, כניסת DMX, קוטביות A/B, מתח ההזנה וחיווט/הלחמה. באוסצילוסקופ בודקים תחילה את D8 ואז את יציאות A/B. בודקים את A ו-B בנפרד מול GND משותף או באמצעות מדידה דיפרנציאלית מתאימה; לא מהדקים את אדמת הסקופ על קו A או B.

**תוצאת הבדיקה מ-28.12.2026:** בתחילה ה-Nano אישר פקודות USB, אך לא הייתה תגובה בפנס לאחר הלחמת החוטים. לאחר מכן יובל אישר: "הכל עובד". השינוי המדויק שפתר את התקלה לא דווח, ולכן אין לייחס אותו לחוט או רכיב מסוים.

## 7. קוד Arduino מלא — גרסה v2 שנבדקה

הקוד הבא הוא העתק של קובץ המקור בפרויקט, ללא שינוי.


```cpp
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
```
