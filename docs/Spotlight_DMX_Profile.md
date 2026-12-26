# RGBW Spotlight DMX Profile & Setup Guide

This document serves as a quick-reference guide for controlling the generic 6-channel RGBW spotlights used in the Omer Mirror Ball Project. 

Keep this file for future projects to ensure you can quickly write software or configure hardware consoles to control these specific lights without having to reverse-engineer them again.

---

## 1. DMX Channel Map (6-Channel Mode)

This spotlight operates in a strict 6-channel configuration. 

| Channel | Function | Description |
| :--- | :--- | :--- |
| **CH 1** | **Master Mode / Macro** | Determines the operating mode of the light. **(CRITICAL: Must be 255 for manual control)** |
| **CH 2** | **Red** | Red LED Intensity (0 = Off, 255 = 100%) |
| **CH 3** | **Green** | Green LED Intensity (0 = Off, 255 = 100%) |
| **CH 4** | **Blue** | Blue LED Intensity (0 = Off, 255 = 100%) |
| **CH 5** | **White** | White LED Intensity (0 = Off, 255 = 100%) |
| **CH 6** | **FX / Strobe** | Built-in effects. Keep at 0 for solid light. Setting to 255 overrides the light to OFF. |

---

## 2. Channel 1 (Mode) Values

Channel 1 is **not** a master dimmer. It is a macro selector. If you send the wrong value to CH 1, the light will ignore the RGBW sliders and play built-in effects.

*   `0`: **Auto-Blink Mode** (All colors will blink randomly).
*   `69`: **Auto Color Jump Mode** (Fades/jumps between all colors automatically).
*   `86`: **Built-in Strobe Mode** (Flashes the current colors).
*   `255`: **MANUAL DMX CONTROL**. (This unlocks Channels 2, 3, 4, and 5).

---

## 3. Recommended Default State (For Software)

If you are writing custom software (like on an ESP32) to control the colors via sliders, you must initialize your DMX array with these default values to prevent the light from blinking wildly on boot:

```c
dmx_data[1] = 255;  // CH1: Lock into Manual Mode
dmx_data[2] = 0;    // CH2: Red off
dmx_data[3] = 0;    // CH3: Green off
dmx_data[4] = 0;    // CH4: Blue off
dmx_data[5] = 0;    // CH5: White off
dmx_data[6] = 0;    // CH6: FX off
```

---

## 4. Multi-Device Addressing (Daisy Chaining)

When chaining multiple of these spotlights together, increment the DMX starting address on the back of the physical light by **6** for every new light.

*   **Spotlight 1:** Address `A001` (Uses DMX Channels 1-6)
*   **Spotlight 2:** Address `A007` (Uses DMX Channels 7-12)
*   **Spotlight 3:** Address `A013` (Uses DMX Channels 13-18)
*   **Spotlight 4:** Address `A019` (Uses DMX Channels 19-24)

---

## 5. Hardware & RS485 Quirks

*   **Refresh Rate:** These specific lights use cheaper internal processors. If you send DMX frames too fast (e.g., 44Hz standard maximum), the light may drop frames, resulting in random color "spikes" or flickers. 
    *   *Solution:* Slow down the DMX transmission loop to **~25Hz (40ms delay between frames)**.
*   **Grounding:** DMX over RS485 requires a common ground. If you experience random spikes even at 25Hz, ensure the ground pin of your RS485 module is tied to the ground of the DMX connector. 
*   **Auto-Flow RS485 Modules (XY-017):** If using an automatic flow control RS485 chip, the MAB (Mark After Break) must be kept strictly to **12µs**. If it is longer, the chip drops out of TX mode and corrupts the DMX Start Code.


## 6. Nano ESP32 + XY-017 single-fixture bench test (2026-12-26)

The [tested Arduino firmware, Windows RGBW console and Hebrew hookup guide](../examples/NanoESP32_XY017_DMX_Test/README.md) are available as an independent example. The main ESP-IDF console is unchanged.

- Nano D8 (GPIO17/UART2) goes to the XY-017 TTL input (normally RXD; verify the module's label). Use 3.3 V and common ground on the TTL side.
- The cable used in the test was a three-pin DMX cable purchased on AliExpress: white wire to A+, red to B-, yellow suspected to be signal common. Verify continuity to XLR pins 3, 2 and 1 respectively with the cable disconnected before connecting; wire colors are not standardized.
- Fixture address: A001, CH1=255, CH6=0; RGBW on CH2-5. Full DMX refresh: about 25 Hz. D8 scope measurement: 3.3 V logic, approximately 154 us BREAK, 16 us MAB and 4 us bits.
- **Fixture-specific observation:** moving the controller cable from the nonresponding DMX IN socket to the fixture's DMX OUT socket restored full color, intensity and blackout control (confirmed by Yuval). This is not the standard connection direction. A pass-through wiring arrangement, connector fault or cable/adapter issue may explain it; root cause has not been verified. Do not connect two active transmitters to a bus.

