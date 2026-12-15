# 00 System Overview

Subject: the Quansheng UV-K5 V3 main board (dual-band handheld transceiver, VHF 136–174 MHz / UHF 400–470 MHz).

## 0.1 Main Parts

| Ref | Part | Function |
|---|---|---|
| U10 | BK4829 | RF transceiver IC (QFN32) with PAOUT / LNAIN / VRAMP / GPIO |
| U11 | PY32F071 | Main MCU; controls U10 over a 3-wire interface (bit-banged) |
| U15 | BA2904 | Dual op-amp forming the transmit power control loop (APC), **not an audio amplifier** |
| U16 | BK1080 | FM broadcast receiver; its signal is tapped from the VHF receive branch |
| Q12 | 2SC3356 | TX pre-driver |
| Q19 | 2SK3078A | TX driver FET |
| Q18 | RD02LUS2 | Final PA MOSFET |
| Q8 / Q9 | 2SC4226 | UHF / VHF receive LNAs |
| U4 / U5 / U6 / U8 / U9 | UMC4NTR | Dual digital-transistor high-side power switches (DTA114Y + DTC114E) |
| Q10 / Q3 | SI2301 | P-channel MOSFET high-side switches |
| Q11 / Q17 / Q4 / Q6 / Q16 | DTC114E | Digital transistors with built-in bias resistors |
| Y1 | 26 MHz TCXO | Fed to U10 XI (pin 5) through C115; XO (pin 4) left open |
| U13 | PY25Q16 | SPI flash for settings and calibration data (V3 has no I2C EEPROM) |

## 0.2 Power Structure

- The battery is **two Li-ion cells in series** (7.4 V nominal, 8.4 V full), connected through J2; this rail is VBATT.
- VBATT → power/volume switch W1 → VBATT_SW (W1.5 is the volume potentiometer wiper).
- U14 (LDO) regulates VBATT_SW down to **VCC 3.3 V**. The BK4829 is fed from VCC through L24; the MCU uses VC4 (VCC through R103, 0 Ω).
- **VC3** is VBATT_SW switched by Q10 (SI2301). It is only powered during transmit and supplies the APC op-amp, the TX band switches and the D9/D19 protection bias.
- The PA drains are fed from VBATT through R117∥R118∥R119 (3 × 0.39 Ω) and are **always connected**; no switch controls them. Transmit is turned off by removing the gate bias, not by cutting drain current (see [06 APC](06-apc-power-control.md)).
- The LN4898 audio amplifier runs directly from VBATT_SW (operating range 3.2–12 V).

## 0.3 MCU Peripherals and Buses (from armel's V3 firmware)

| Peripheral | Interface | MCU pins |
|---|---|---|
| BK4829 | 3-wire SPI, **bit-banged on GPIO** | PF9 → R86 → SCN, PB8 → R85 → SCK, PB9 → R87 → SDATA (bidirectional) |
| BK1080 | I2C, bit-banged, address 0x80 | PF5 → SCLK, PF6 → SDIO (R89 47 k pull-up) |
| ST7565 LCD | Hardware SPI1 | PA5 SCK, PA7 MOSI, PB2 CS, PA6 A0 |
| PY25Q16 flash | Hardware SPI2 + DMA | PA0–PA3 |
| UART | USART1 | PA9 TX → R121 → J3.1; PA10 RX → R136 → J4.5 (PB10 PTT also on J4.5) |
| Audio amp SD | GPIO | PA8, high = amplifier on |
| USB | D+/D− | PA11 / PA12 |

## 0.4 Audio Path (brief)

The stock audio path has no op-amps:

- Microphone: MIC → J4 switch → C149 → R131 0 Ω → BK4829 MICN.
- Speaker: BK4829 EARO is passively summed with BK1080 LOUT through R59 / C103 / R60 → LN4898 → speaker.

## 0.5 The Core Idea of the Control Architecture

The RF front end **has no dedicated RF switch IC**. Instead, power is first split into several rails, and each rail forward-biases its own PIN switching diodes. Whether an RF path is on or off is a side effect of power switching; there is no dedicated "RF switch control pin" anywhere on the board.

Control has three layers, all driven by BK4829 GPIOs (the MCU controls them indirectly by writing BK4829 registers):

1. **Main RX/TX switches**: GPIO6 enables the RX main rail (3.3 V); GPIO5 enables the TX rail VC3.
2. **Band select**: GPIO3 selects UHF, GPIO2 selects VHF; RX and TX share the same pair of select pins.
3. **RF paths**: each band rail pushes DC through current-limiting resistors and inductors into the PIN diodes; whether a diode conducts decides which way the RF goes.

A band rail = main rail AND band select, which is a hardware AND. However, **there is no hardware interlock between the two main rails, nor between the two band selects**. Mutual exclusion is entirely up to firmware. See [03 PIN-Diode RX/TX and Band Switching](03-pin-diode-switching.md).
