# 01 BK4829 Pins and GPIO

## 1.1 Pin Table (checked pin by pin against the vendor QFN32 pinout)

| Pin | Name | Connection on this board | Pin | Name | Connection on this board |
|---|---|---|---|---|---|
| 1 | GPIO1 | Q1 base → green LED D5 | 17 | PAOUT | C167 15 pF → Q12 base |
| 2 | GPIO0 | Q2 base → red LED D7 | 18 | VRAMP | C113 1 µF to ground; R148 10 k → APC reference |
| 3 | VCC | From VCC through L24 1 µH | 19–24 | NC | Pin 22 has C114, pin 24 grounded |
| 4 | XO | Open (TCXO used) | 25 | SCK | R85 1 k → MCU PB8 |
| 5 | XI | C115 1 nF ← Y1 26 MHz | 26 | SCN | R86 1 k → MCU PF9 |
| 6, 7 | NC | Open | 27 | SDATA | R87 1 k → MCU PB9 |
| 8 | EARO | R59 680 Ω → audio path | 28 | GPIO6 | U8 pin 2 (RX main rail enable) |
| 9, 10 | NC | Open | 29 | GPIO5 | R37 1 k → Q11 (TX rail VC3 enable) |
| 11 | VCC | Same net as pin 3 | 30 | GPIO4 | Open, unused |
| 12 | NC | Open | 31 | GPIO3 | U9 pin 2, R48 → U4 (UHF select) |
| 13 | MICN | Microphone | 32 | GPIO2 | U6 pin 2, R47 → U5 (VHF select) |
| 14 | MICP | Microphone | 33–36 | Ground pads | GND |
| 15 | LNAIN | C101 100 pF ← RX combining node | | | |
| 16 | NC | Open | | | |

## 1.2 The GPIO Numbering Trap

On the BK4829, GPIO1 / GPIO0 are on pins 1 / 2, and GPIO6 through GPIO2 are on pins 28 through 32 in **descending** order. This is the opposite of the common BK4819 convention, "GPIO0 = pin 28, ascending".

The older Chinese annotations and the embedded truth-table bitmap on the schematic follow the BK4819 ascending convention (only GPIO3 = pin 31 happens to match). The enum names in the open-source firmware (such as `GPIO0_PIN28_RX_ENABLE`) also keep the BK4819 naming, but the register bits actually written are correct (see [07 Firmware Verification](07-firmware-verification.md)).

| Pin | Old annotation / firmware enum name | Datasheet | Function | REG_33 bit |
|---|---|---|---|---|
| 28 | GPIO0 | **GPIO6** | RX main rail enable | bit6 |
| 29 | GPIO1 | **GPIO5** | TX rail VC3 enable | bit5 |
| 30 | GPIO2 | **GPIO4** | Unused | — |
| 31 | GPIO3 | GPIO3 | UHF band select | bit3 |
| 32 | GPIO4 | **GPIO2** | VHF band select | bit2 |
| 1 | — | GPIO1 | Green LED D5 | bit1 |
| 2 | — | GPIO0 | Red LED D7 | bit0 |

> When writing the BK4829 GPIO output register, RX enable is bit6, TX enable is bit5, UHF is bit3 and VHF is bit2. Writing bit0 / bit1 / bit4 as the old annotations suggest will scramble every function.

## 1.3 Control Signals and the Five Operating States

All control pins are active high.

| State | GPIO6 pin 28 | GPIO5 pin 29 | GPIO3 pin 31 | GPIO2 pin 32 |
|---|---|---|---|---|
| VHF receive | 1 | 0 | 0 | 1 |
| UHF receive | 1 | 0 | 1 | 0 |
| VHF transmit | 0 | 1 | 0 | 1 |
| UHF transmit | 0 | 1 | 1 | 0 |
| Standby / power save | 0 | 0 | 0 | 0 |
| **Forbidden** | 1 | 1 | x | x |

The PIN diodes that conduct in each state are listed in [03, section 3.3](03-pin-diode-switching.md).
