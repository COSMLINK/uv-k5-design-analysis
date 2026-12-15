# Quansheng UV-K5 V3 Main Board Design Analysis

English | [中文](README.md)

An analysis of the circuit design of the Quansheng UV-K5 V3 dual-band handheld transceiver main board (BK4829 + PY32F071), focused on the **RF front end**: RX/TX and band switching, the receive chain, the transmit chain, APC power control, and verification of these inferences against open-source firmware.

All conclusions come from netlist reconstruction and calculation on the physical board, cross-checked against open-source firmware. Values marked "inferred" or "estimated" need confirmation by measurement.

## The Board's Design Idea in One Paragraph

The RF front end has no dedicated RF switch IC. Four BK4829 GPIOs first carve out several power rails (the RX main rail, the TX rail VC3 and four band rails), and each rail forward-biases its own PIN diodes, so which way the RF goes is a side effect of power switching. In hardware, a band rail is "main rail AND band select", but there is no hardware interlock between RX and TX or between the two bands; mutual exclusion relies entirely on the firmware's write order. Transmit power is controlled by an op-amp loop (APC) that regulates the PA drain current, and power flatness comes from per-frequency calibration.

## Contents

| Document | Topics |
|---|---|
| [00 System Overview](docs/en/00-system-overview.md) | Main parts, power structure, MCU peripherals and buses, control architecture |
| [01 BK4829 Pins and GPIO](docs/en/01-bk4829-pins-and-gpio.md) | Pin table, the GPIO numbering trap, the five operating states |
| [02 Power Switching Layer](docs/en/02-power-switching.md) | UMC4N high-side switches, RX main rail, TX rail VC3, band rails |
| [03 PIN-Diode RX/TX and Band Switching](docs/en/03-pin-diode-switching.md) | Three control layers, how PIN switches work, truth table, RX/TX switching details, PTT sequence |
| [04 Receive Chain](docs/en/04-receive-chain.md) | UHF / VHF LNAs, matching and combining |
| [05 Transmit Chain](docs/en/05-transmit-chain.md) | Three amplifier stages, band-tuned Q12, interstage matching, two elliptic low-pass filters |
| [06 APC Transmit Power Control](docs/en/06-apc-power-control.md) | Current sensing, error amplifier, gate-bias actuation, dynamics, discharge at TX off |
| [07 Firmware Verification](docs/en/07-firmware-verification.md) | GPIO mapping, exclusion, PTT sequence, VRAMP and power calibration checked against open-source firmware |

Suggested reading order: 00 → 01 → 02 → 03, then 04–06 as interested; 07 verifies the earlier inferences.

## Repository Layout

```
.
├── README.md      Chinese readme
├── README.en.md   English readme
├── docs/
│   ├── zh/        Design analysis (Chinese)
│   ├── en/        Design analysis (English)
│   └── img/       Diagrams (SVG, Chinese and English)
├── schematic/     PDF schematic (to be added)
└── LICENSE        CC BY-SA 4.0
```

## Sources

- BK4829 vendor datasheet (pin definitions).
- Mitsubishi RD02LUS2 datasheet: https://www.mitsubishielectric.co.jp/semiconductors/hf/products/datasheet/rd02lus2.pdf
- UMC4NTR (DTA114Y + DTC114E): https://www.lcsc.com/product-detail/C122978.html
- Open-source firmware (only function names and behaviour are cited; no code is copied):
  - armel/uv-k1-k5v3-firmware-custom (K1/K5 V3, BK4829): https://github.com/armel/uv-k1-k5v3-firmware-custom
  - egzumer/uv-k5-firmware-custom (K5 V1, BK4819, commit 7607f0a): https://github.com/egzumer/uv-k5-firmware-custom

## License

The documents and diagrams in this repository (`README*.md`, `docs/`) are © 2026 COSMLINK and licensed under the [Creative Commons Attribution-ShareAlike 4.0 International License (CC BY-SA 4.0)](https://creativecommons.org/licenses/by-sa/4.0/). See [LICENSE](LICENSE) for the full text. If you share or adapt them, give credit and release your version under the same license.

The schematic in `schematic/` is copyrighted by the original manufacturer and is not covered by this license.

## Disclaimer

This repository is a personal study and analysis notebook and is not affiliated with Quansheng. "Quansheng", "UV-K5" and similar names belong to their respective owners. Most values here are estimates calculated from the schematic; measure before modifying any RF or transmit circuitry, and follow your local radio regulations.
