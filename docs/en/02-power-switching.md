# 02 Power Switching Layer

## 2.1 The UMC4N High-Side Switch Cell

U4, U5, U6, U8 and U9 are all ROHM UMC4NTR (SOT-353). Each contains a DTA114Y (PNP digital transistor) and a DTC114E (NPN digital transistor), with the NPN collector driving the PNP base. Together they form an **NPN-driven PNP high-side switch, active high and non-inverting**. All five instances are wired identically:

| Pin | Connection | Function |
|---|---|---|
| 1 | Ground | NPN emitter |
| 2 | Control input | NPN base (built-in 10 k series + 10 k base-emitter) |
| 3 | Supply input | PNP emitter |
| 4 | Switched output | PNP collector |
| 5 | Open | Internal node shared by the NPN collector and PNP base |

The direction can be confirmed from topology alone: U8 pin 3 connects to VCC, and U8 pin 4 becomes the supply input (pin 3) of U6 and U9, with 100 nF decoupling on it, so it can only be a supply output.

## 2.2 RX Main Rail (controlled by GPIO6)

```
GPIO6 = 1
 └ U8 (UMC4N) on → RX main rail = 3.3 V (test point A29)
    ├ C92 100 nF / C99 100 nF / C145 1 nF decoupling
    ├ R6 3.3 k ──→ forward-biases D16 / D15 (antenna-side T/R switch)
    ├ Q17 base ──→ provides the DC return for D16 / D15
    ├ U9 pin 3 ──→ if GPIO3 = 1, outputs the UHF-RX rail
    └ U6 pin 3 ──→ if GPIO2 = 1, outputs the VHF-RX rail
```

## 2.3 TX Rail VC3 (controlled by GPIO5)

```
GPIO5 = 1
 └ R37 1 k → Q11 (DTC114E) on
    └ pulls Q10 gate low through R36 470 Ω (R35 10 k gate-source pull-up)
       └ Q10 (SI2301) on → VBATT_SW through L23 → VC3
          ├ U15 pin 8 ──→ APC op-amp powered
          ├ R147 10 k ──→ bleed to ground
          ├ R135 470 Ω → L26 2.2 µH → RX common node, forward-biases D9 / D19, shorting the RX input
          ├ R34 56 Ω → U4 pin 3 ──→ if GPIO3 = 1, outputs the UHF-TX rail
          └ R42 56 Ω → U5 pin 3 ──→ if GPIO2 = 1, outputs the VHF-TX rail
```

> **Easy to misread**: the Q19 and Q18 drain supply comes straight from VBATT through R117∥R118∥R119 and is always on. What decides whether the radio transmits is the gate bias: with VC3 off, U15 has no supply, the APC output is 0, and both enhancement-mode FETs have zero gate voltage and stay off.

## 2.4 Band Rails

| Band | RX-side switch | TX-side switch |
|---|---|---|
| UHF (GPIO3) | U9, supplied from the RX main rail → UHF-RX rail | U4, driven through R48 1 k, supplied from VC3 through R34 56 Ω → UHF-TX rail |
| VHF (GPIO2) | U6, supplied from the RX main rail → VHF-RX rail | U5, driven through R47 1 k, supplied from VC3 through R42 56 Ω → VHF-TX rail |

- Because U9/U6 are supplied from the RX main rail and U4/U5 from VC3, every band rail is naturally "main rail AND band select".
- R34/R42 (56 Ω) carry the whole TX band-rail current (about 50 mA on UHF) and drop 2–3 V, so the UHF-TX rail is only about 4.3–5.1 V and the VHF-TX rail about 5.2–6.0 V, not the full VC3 voltage.
- Which rail is UHF and which is VHF can be confirmed independently from the TX low-pass filter values (the set with larger capacitors has the lower cutoff, so it is VHF); the RX side cross-checks the same way.

## 2.5 What This Board Does Not Have

- There is **no hardware interlock** between GPIO6 and GPIO5, nor between GPIO3 and GPIO2. If both are 1, transmit power is shorted to ground through D15/D16 → D9/D19. Mutual exclusion is a firmware responsibility; see [07 Firmware Verification](07-firmware-verification.md).

## 2.6 Main Node Names

Most nodes on the schematic have no net labels. These documents refer to them by "rail name + locating part":

| Name used here | Location |
|---|---|
| RX main rail (3.3 V) | U8.4, test point A29 |
| UHF-RX rail / VHF-RX rail | U9.4 / U6.4 |
| VC3 (TX main rail) | Q10 drain |
| UHF-TX rail / VHF-TX rail | U4.4 / U5.4 (test point A26) |
| PA supply | Lower end of R117–R119 |
| APC node | Junction of R152 / C57 / R15 / R23 |
| RX common node | Junction of C22 / L12 / L31 / D9 / D19 |
| RX combining node | D13 / D14 cathodes, top of R45 |
| Q12 collector | Junction of L20 / L21 |
| Q18 drain (PA output) | Junction of C24 / C26 / L9 / L11 |
| Antenna node | Junction of C7 / C8 / C9 / D21 / L1 |
| Antenna connector | J1, junction of L1 and L32 |
