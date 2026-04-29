# ESP32-S3-LCD-EV-Board v1.5 -- Developer Reference Guide

Complete reference for setting up, building, and debugging projects on this board.
Written from hands-on experience -- every gotcha documented here was hit in practice.

---

## 1. Hardware Specifications

| Parameter | Value |
|---|---|
| **Main board** | ESP32-S3-LCD-EV-Board v1.5 |
| **Module** | ESP32-S3-WROOM-1-N16R16V |
| **SoC** | ESP32-S3 (dual-core Xtensa LX7, 240 MHz) |
| **Flash** | 16 MB (QIO mode) |
| **PSRAM** | 16 MB **Octal** (NOT quad) |
| **Sub-board** | SUB2 (3.95-inch, 480x480 pixels) |
| **LCD controller** | GC9503CV |
| **LCD interface** | RGB (parallel) -- initialized via 3-wire SPI, then driven via RGB |
| **Touch controller** | FT5x06 |
| **Touch interface** | I2C |
| **I2C pins** | SDA = GPIO47, SCL = GPIO48 |
| **Audio codec** | ES8311 (speaker) + ES7210 (microphone) |
| **USB** | USB-C for programming and UART |
| **Chip revision** | v0.2 |

### Pin Map (key pins managed by BSP)

The BSP (`espressif/esp32_s3_lcd_ev_board`) manages all LCD, touch, and audio pins.
You do NOT need to configure individual pins -- the BSP handles it. Key allocations:

| Function | Pins |
|---|---|
| RGB LCD data | 16 GPIO pins (managed by BSP) |
| RGB LCD HSYNC/VSYNC/DE/PCLK | Dedicated GPIOs (managed by BSP) |
| LCD backlight | Via IO expander (not direct GPIO) |
| LCD reset | Via IO expander (not direct GPIO) |
| Touch I2C SDA | GPIO47 |
| Touch I2C SCL | GPIO48 |
| Audio I2S/I2C | Managed by BSP |
| PSRAM | GPIO35, 36, 37 (reserved, not usable for other purposes) |

---

## 2. Development Environment Setup

### Required Software

| Software | Version | Notes |
|---|---|---|
| **ESP-IDF** | v5.3 or newer (v5.4+ recommended) | The BSP requires >= 5.3 |
| **Python** | 3.8+ | Bundled with ESP-IDF installer |
| **CMake** | 3.16+ | Bundled with ESP-IDF |
| **Ninja** | Any recent | Bundled with ESP-IDF |

### Installation

1. Download ESP-IDF installer from https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/get-started/
2. Install to `C:\Espressif` (default)
3. Use the **ESP-IDF CMD** or **ESP-IDF PowerShell** shortcut to get a terminal with the environment set up

### IDE Options

| IDE | How to use |
|---|---|
| **Cursor** | Open project folder, use integrated terminal with ESP-IDF env sourced |
| **VS Code + ESP-IDF Extension** | Install `espressif.esp-idf-extension`, it manages everything |
| **Command line** | Use ESP-IDF terminal directly |
| **Arduino IDE** | NOT supported for this board -- do not use |

### UART Monitoring

- `idf.py -p COMx monitor` -- best option, decodes crash backtraces automatically
- PuTTY -- works for viewing raw output, set baud to **115200**
- Cursor terminal -- run `idf.py monitor` directly in the integrated terminal

---

## 3. Critical Configuration Rules

### RULE 1: NEVER build on Google Drive

**Symptom**: `ninja: error: manifest 'build.ninja' still dirty after 100 tries`
**Cause**: Google Drive continuously syncs files, modifying timestamps during build.
Ninja detects the changes and enters an infinite regeneration loop.

**Solution**: Always keep the project on a local drive (e.g. `C:\ESP32-Projects\`).
You can copy final source files back to Google Drive for backup, but never build there.

### RULE 2: Always delete `sdkconfig` before first build

**Symptom**: Settings in `sdkconfig.defaults` are ignored (wrong PSRAM mode, wrong
flash size, I2C conflict still present).
**Cause**: ESP-IDF only reads `sdkconfig.defaults` when no `sdkconfig` file exists.
If `sdkconfig` already exists (from `set-target` or a previous build), defaults are
ignored.

**Solution**:
```powershell
del sdkconfig
rmdir /s /q build
idf.py set-target esp32s3
idf.py build
```

### RULE 3: PSRAM must be Octal, not Quad

**Symptom**: `E quad_psram: PSRAM ID read error: 0x00ffffff` followed by
`E cpu_start: Failed to init external RAM!` and `abort()`
**Cause**: The board has **octal** PSRAM. If the config says quad, the SoC uses the
wrong protocol and cannot communicate with the PSRAM chip.

**Required settings** (in `sdkconfig.defaults`):
```
CONFIG_SPIRAM=y
CONFIG_SPIRAM_MODE_OCT=y
CONFIG_SPIRAM_SPEED_80M=y
```

**Verification**: On successful boot, serial output should show `opi_psram:` or
`oct_psram:` in the initialization messages. If you see `quad_psram:`, the config
is wrong.

### RULE 4: Flash must be QIO mode, 16MB

**Symptom**: Boot log shows `SPI Mode: DIO` or `SPI Flash Size: 2MB/4MB`
**Cause**: Default ESP-IDF config uses DIO and 2MB. This board needs QIO and 16MB.

**Required settings**:
```
CONFIG_ESPTOOLPY_FLASHMODE_QIO=y
CONFIG_ESPTOOLPY_FLASHSIZE_16MB=y
```

### RULE 5: I2C conflict -- disable legacy codec I2C

**Symptom**: `E i2c: CONFLICT! driver_ng is not allowed to be used with this old driver`
followed by `abort()`. Crash happens before LCD init, so screen stays black.
**Cause**: The `esp_codec_dev` component (audio codec) defaults to using the legacy
I2C driver (`driver/i2c.h`). The touch driver and BSP use the new I2C driver
(`driver/i2c_master.h`). ESP-IDF 5.3+ aborts if both are linked.

**Required setting**:
```
CONFIG_CODEC_I2C_BACKWARD_COMPATIBLE=n
```

This forces `esp_codec_dev` to use the new I2C driver. All components then use
`driver/i2c_master.h` exclusively. No legacy I2C code is linked.

### RULE 6: Cache line size must be 64 bytes for bounce buffer

**Required when using bounce buffer mode** (recommended for stable RGB display):
```
CONFIG_ESP32S3_DATA_CACHE_LINE_64B=y
CONFIG_BSP_LCD_RGB_BOUNCE_BUFFER_MODE=y
```

---

## 4. New Project Template

To create a new project for this board, you need exactly 5 files:

### File 1: `CMakeLists.txt` (project root)

```cmake
cmake_minimum_required(VERSION 3.16)

set(COMPONENTS main)
include($ENV{IDF_PATH}/tools/cmake/project.cmake)
add_compile_options("-Wno-attributes")
project(my_project_name)
```

### File 2: `partitions.csv` (project root)

```csv
# Name,   Type, SubType, Offset,   Size, Flags
nvs,      data, nvs,     0x9000,  0x6000,
phy_init, data, phy,     0xf000,  0x1000,
factory,  app,  factory, 0x10000, 0x300000,
```

The `factory` partition is 3 MB. Increase if your app is larger. Max usable with
16 MB flash is approximately 0xF00000 (15 MB minus overhead).

### File 3: `sdkconfig.defaults` (project root)

```
CONFIG_IDF_TARGET="esp32s3"

# Flash (16MB, QIO)
CONFIG_ESPTOOLPY_FLASHMODE_QIO=y
CONFIG_ESPTOOLPY_FLASHSIZE_16MB=y

# Partition table
CONFIG_PARTITION_TABLE_CUSTOM=y
CONFIG_PARTITION_TABLE_CUSTOM_FILENAME="partitions.csv"

# Compiler
CONFIG_COMPILER_OPTIMIZATION_PERF=y

# PSRAM (16MB OCTAL -- critical, do not change to quad)
CONFIG_SPIRAM=y
CONFIG_SPIRAM_MODE_OCT=y
CONFIG_SPIRAM_FETCH_INSTRUCTIONS=y
CONFIG_SPIRAM_RODATA=y
CONFIG_SPIRAM_SPEED_80M=y

# CPU
CONFIG_ESP_DEFAULT_CPU_FREQ_MHZ_240=y

# Cache (required for bounce buffer)
CONFIG_ESP32S3_DATA_CACHE_LINE_64B=y

# FreeRTOS
CONFIG_FREERTOS_HZ=1000

# BSP selection
CONFIG_BSP_SELECT_ESP32_S3_LCD_EV_BOARD=y

# RGB LCD double buffer + bounce buffer
CONFIG_BSP_LCD_RGB_BUFFER_NUMS=2
CONFIG_BSP_LCD_RGB_BOUNCE_BUFFER_MODE=y

# LVGL anti-tearing
CONFIG_BSP_DISPLAY_LVGL_AVOID_TEAR=y
CONFIG_BSP_DISPLAY_LVGL_DIRECT_MODE=y

# I2C CONFLICT FIX (critical -- do not remove)
CONFIG_CODEC_I2C_BACKWARD_COMPATIBLE=n

# LVGL 9
CONFIG_LV_CONF_SKIP=y
CONFIG_LV_USE_CLIB_MALLOC=y
CONFIG_LV_USE_CLIB_SPRINTF=y
CONFIG_LV_USE_CLIB_STRING=y
CONFIG_LV_FONT_MONTSERRAT_12=y
CONFIG_LV_FONT_MONTSERRAT_16=y
```

Add more LVGL configs as needed for your specific application.

### File 4: `main/idf_component.yml`

```yaml
description: "My ESP32-S3-LCD-EV-Board project"

dependencies:
  espressif/esp32_s3_lcd_ev_board:
    version: "^4.0.3"
```

The BSP component automatically pulls in all sub-dependencies:
- `espressif/esp_lcd_gc9503` (LCD driver)
- `espressif/esp_lcd_touch_ft5x06` (touch driver)
- `espressif/esp_lvgl_port` (LVGL integration)
- `espressif/esp_codec_dev` (audio codec)
- `lvgl/lvgl` (LVGL library v9)

### File 5: `main/CMakeLists.txt`

```cmake
idf_component_register(
    SRCS "main.c"
    INCLUDE_DIRS ".")
```

If using LVGL demos (benchmark, etc.), expand to:

```cmake
set(LV_DEMO_DIR "")
set(LV_DEMOS_SOURCES "")
if(CONFIG_LV_USE_DEMO_BENCHMARK)
    list(APPEND LV_DEMO_DIR ../managed_components/lvgl__lvgl/demos)
    file(GLOB_RECURSE LV_DEMOS_SOURCES ${LV_DEMO_DIR}/*.c)
endif()

idf_component_register(
    SRCS "main.c" ${LV_DEMOS_SOURCES}
    INCLUDE_DIRS "." ${LV_DEMO_DIR})

if(CONFIG_LV_USE_DEMO_BENCHMARK)
    set_source_files_properties(
        ${LV_DEMOS_SOURCES}
        PROPERTIES COMPILE_OPTIONS
        -DLV_LVGL_H_INCLUDE_SIMPLE)
endif()
```

### Minimal `main/main.c`

```c
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "esp_log.h"
#include "bsp/esp-bsp.h"

static const char *TAG = "app";

void app_main(void)
{
    // BSP initializes: LCD (GC9503CV), touch (FT5x06), IO expander, LVGL
    bsp_display_start();
    bsp_display_backlight_on();

    bsp_display_lock(0);
    // --- Your LVGL UI code here ---
    // Example: create a label
    lv_obj_t *label = lv_label_create(lv_screen_active());
    lv_label_set_text(label, "Hello from ESP32-S3!");
    lv_obj_center(label);
    bsp_display_unlock();

    while (1) {
        vTaskDelay(pdMS_TO_TICKS(1000));
    }
}
```

---

## 5. Build Commands Quick Reference

```powershell
# First-time setup (run once per new project)
cd C:\ESP32-Projects\my-project
idf.py set-target esp32s3

# Build
idf.py build

# Flash (replace COMx with your port)
idf.py -p COM5 flash

# Monitor serial output
idf.py -p COM5 monitor

# Build + flash + monitor in one command
idf.py -p COM5 build flash monitor

# Clean build (when changing sdkconfig.defaults or switching configs)
del sdkconfig
rmdir /s /q build
idf.py set-target esp32s3
idf.py build

# Open menuconfig (graphical config editor)
idf.py menuconfig

# Check what COM port the board is on
# Windows: Device Manager > Ports (COM & LPT)
# Or in PowerShell:
Get-WMIObject Win32_SerialPort | Select-Object DeviceID, Description
```

---

## 6. Troubleshooting Quick Reference

| Symptom | Cause | Fix |
|---|---|---|
| `i2c: CONFLICT! driver_ng...` then `abort()` | Legacy + new I2C drivers both linked | Set `CONFIG_CODEC_I2C_BACKWARD_COMPATIBLE=n` |
| `quad_psram: PSRAM ID read error` then `abort()` | PSRAM mode set to quad instead of octal | Set `CONFIG_SPIRAM_MODE_OCT=y`, delete `sdkconfig`, rebuild |
| `SPI Mode: DIO` in boot log | `sdkconfig.defaults` not applied | Delete `sdkconfig` and `build/`, rebuild from scratch |
| `build.ninja still dirty after 100 tries` | Project on Google Drive or synced folder | Move project to local drive (`C:\`) |
| Black screen, no crash in log | LCD init may not have run, or backlight not on | Check that `bsp_display_start()` and `bsp_display_backlight_on()` are called |
| Black screen with crash in log | Read the crash message -- usually I2C or PSRAM | Follow the specific fix for the error message |
| `Failed to init external RAM` | Wrong PSRAM config | See PSRAM section above |
| Flash size error / partition doesn't fit | Flash size set too small | Set `CONFIG_ESPTOOLPY_FLASHSIZE_16MB=y` |
| Build takes 45+ minutes | Building on network/cloud drive | Move to local SSD |
| `sdkconfig.defaults` changes have no effect | Stale `sdkconfig` overrides defaults | Delete `sdkconfig`, rebuild |
| COM port changes between reboots | Normal Windows USB behavior | Check Device Manager for current port |
| `esp_image: image at 0x10000 has invalid magic byte` | Flashed wrong binary or partial flash | Run `idf.py -p COMx erase-flash` then reflash |

---

## 7. BSP API Quick Reference

The BSP (`espressif/esp32_s3_lcd_ev_board`) provides these key functions:

```c
#include "bsp/esp-bsp.h"

// Display
bsp_display_start();              // Init LCD + LVGL + touch
bsp_display_backlight_on();       // Turn on backlight
bsp_display_backlight_off();      // Turn off backlight
bsp_display_lock(timeout_ms);     // Lock LVGL mutex (0 = wait forever)
bsp_display_unlock();             // Unlock LVGL mutex

// Touch is initialized automatically by bsp_display_start()
// LVGL input device is registered automatically

// Audio (if needed)
bsp_audio_init(NULL);             // Init audio codec
bsp_audio_poweramp_enable(true);  // Enable speaker amplifier

// Buttons
bsp_iot_button_create(NULL, NULL, 0);  // Init onboard buttons
```

Always wrap LVGL calls between `bsp_display_lock()` and `bsp_display_unlock()`.

---

## 8. Display Configuration Options

The BSP supports several display modes. Configure in `sdkconfig.defaults`:

### Mode A: Double buffer + direct mode (recommended, used in template above)
```
CONFIG_BSP_LCD_RGB_BUFFER_NUMS=2
CONFIG_BSP_LCD_RGB_BOUNCE_BUFFER_MODE=y
CONFIG_BSP_DISPLAY_LVGL_AVOID_TEAR=y
CONFIG_BSP_DISPLAY_LVGL_DIRECT_MODE=y
CONFIG_ESP32S3_DATA_CACHE_LINE_64B=y
```

### Mode B: Triple buffer + full refresh (higher FPS, more RAM)
```
CONFIG_BSP_LCD_RGB_BUFFER_NUMS=3
CONFIG_BSP_LCD_RGB_BOUNCE_BUFFER_MODE=y
CONFIG_BSP_DISPLAY_LVGL_AVOID_TEAR=y
CONFIG_BSP_DISPLAY_LVGL_FULL_REFRESH=y
CONFIG_ESP32S3_DATA_CACHE_LINE_64B=y
```

### Mode C: Single buffer, no anti-tear (lowest RAM, may flicker)
```
CONFIG_BSP_LCD_RGB_BUFFER_NUMS=1
```

---

## 9. Useful Links

| Resource | URL |
|---|---|
| Board user guide | https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-lcd-ev-board/user_guide.html |
| BSP component | https://components.espressif.com/components/espressif/esp32_s3_lcd_ev_board |
| BSP source code | https://github.com/espressif/esp-bsp/tree/master/bsp/esp32_s3_lcd_ev_board |
| BSP examples | https://github.com/espressif/esp-bsp/tree/master/examples |
| ESP-IDF docs | https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/ |
| LVGL 9 docs | https://docs.lvgl.io/9/ |
| Flash/PSRAM config | https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-guides/flash_psram_config.html |
| I2C conflict issue | https://github.com/espressif/esp-idf/issues/16146 |

---

## 10. Version History of This Document

| Date | Notes |
|---|---|
| 2026-02-20 | Initial version. Debugged I2C conflict, PSRAM octal mode, Google Drive build issue. ESP-IDF v5.5.3, BSP v4.0.3. |
