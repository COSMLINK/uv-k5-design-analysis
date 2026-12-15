# 03 PIN-Diode RX/TX and Band Switching

> This chapter explains the central design idea of the whole radio: power rails forward-bias PIN diodes, so whether an RF path is on or off is a side effect of power switching.

## 3.1 Three Layers of Control

```
                 BK4829 (MCU writes the GPIO register over the 3-wire bus)
          GPIO6(pin28)         GPIO5(pin29)       GPIO3(pin31)   GPIO2(pin32)
              │                    │                  │              │
  Layer 1  U8 high-side sw     R37→Q11→Q10         (UHF select)   (VHF select)
          VCC→RX main 3.3V    VBATT_SW→L23→VC3        │              │
              │                    │                  │              │
  Layer 2 ┌───┴─────────┐      ┌───┴──────────┐       │              │
          U9(GPIO3)  U6(GPIO2) U4(GPIO3,     U5(GPIO2,
          UHF-RX     VHF-RX    via R34 56Ω)  via R42 56Ω)
                               UHF-TX        VHF-TX
              │                    │
  Layer 3 Each rail pushes DC through a current-limit resistor + choke/bias
          inductor into its PIN diodes
          → diode on = RF path connected; zero bias = open
```

- In layer 2, the supply pins of U9/U6 connect to the RX main rail and those of U4/U5 to VC3, so every band rail = main rail AND band select (a hardware AND).
- There is **no interlock** between the two layer-1 main rails; mutual exclusion is done in firmware (see [07 Firmware Verification](07-firmware-verification.md)).

## 3.2 Why a PIN Diode Works as a Switch

The KDS114E (RX side, interstage, UHF antenna side) and 1SS314 (before and after the TX low-pass filters) used here are band-switching diodes:

- **Forward biased**: a few mA to a few tens of mA of DC floods the I-region with carriers, the RF sees a small resistance, and the signal passes.
- **Zero or reverse biased**: only a junction capacitance under 1 pF remains, about −j400 Ω or more at 435 MHz and over a thousand ohms at 145 MHz, effectively open.
- DC and RF take separate paths: DC flows through the current-limit resistor → inductor (or choke) → diode → inductor → ground (or a return transistor); RF enters and leaves through DC-blocking capacitors, and the inductors and bypass capacitors isolate the DC injection points from the RF path.
- TX-side bias currents (10–35 mA) are two orders of magnitude larger than RX-side ones (about 0.2–0.3 mA). A few watts of RF swing a node by more than ten volts peak, and with too little bias the diode is pushed out of conduction on the negative half-cycle, causing insertion loss and harmonics.

## 3.3 State Truth Table (including D9/D19)

| State | GPIO6 | GPIO5 | GPIO3 | GPIO2 | Rails powered | PIN diodes conducting |
|---|---|---|---|---|---|---|
| VHF receive | 1 | 0 | 0 | 1 | RX main, VHF-RX | D16, D15, D14 |
| UHF receive | 1 | 0 | 1 | 0 | RX main, UHF-RX | D16, D15, D13 |
| VHF transmit | 0 | 1 | 0 | 1 | VC3, VHF-TX | D11, D25, D24, D21, **D9, D19** |
| UHF transmit | 0 | 1 | 1 | 0 | VC3, UHF-TX | D12, D3, D4, D17, D18, D23, D20, **D9, D19** |
| Standby | 0 | 0 | 0 | 0 | None | None |
| **Forbidden** | 1 | 1 | x | x | All | Antenna shorted via D15/D16 → D9/D19 |

## 3.4 Switching in Receive (RX)

**Antenna → RX common node (shared by both bands)**

```
Antenna node ─ C9 470pF ─┬─ D15 ─ D16 ─┬─ C22 470pF ─ RX common node
                        │  (A←K)(A←K) │
                   R124 3.3k        R6 3.3k
                        │             │
                   Q17 collector    RX main 3.3V
                   (C139 1nF to GND)
```

DC: RX main rail → R6 → D16 → D15 → R124 → Q17 → ground, about 0.27 mA. Q17's base hangs directly on the RX main rail, so it saturates as soon as the rail comes up and provides the return path for D15/D16. When the RX main rail drops, the DTC114E's internal base-emitter resistor turns it off reliably, the bottom of R124 becomes high impedance, and D15/D16 are hard to "pump on" by rectified TX RF.

**Why is Q17 a transistor rather than a resistor to ground?** Q17's base takes no control signal; it simply follows the RX main rail. If the bottom of R124 went to ground through a fixed resistor, it would still be a low-impedance ground during transmit: several watts of RF couple in through C9, and a low-impedance ground lets D15/D16 rectify the negative half-cycle into a DC self-bias and "turn themselves on". With Q17 off, this node only floats through R124 3.3 k, which is high impedance; the RF swing is shared across both ends and the diodes are hard to pump on. C139 1 nF bypasses RF at Q17's collector. The built-in base-emitter resistor of the digital transistor makes turn-off at power-down deterministic.

**RX common node → two LNA branches (passive split, no switch)**

L12 18 nH goes to UHF and L31 38 nH goes to VHF; both inductors are always connected. Path selection relies on two things:

1. Only the selected band's LNA is powered: U9 → R32 100 Ω → L17 → Q8 (UHF), or U6 → R30 10 Ω → R33 100 Ω → Q9 (VHF).
2. Only the selected band's combining diode is forward biased: UHF-RX rail → R40 10 k → D13, or VHF-RX rail → R21 10 k → D14. Both cathodes share R45 3.3 k to ground, then go through C101 100 pF into BK4829 LNAIN. About 0.2 mA per branch.

The unselected branch has triple isolation: its LNA is unpowered with no gain, its combining diode is at zero bias with only a few tenths of a pF, and its own frequency-selective network is mismatched at the other band.

**TX side during RX**: VC3 = 0, U4/U5 are unpowered, all TX PIN diodes are at zero bias; the APC output is 0, so Q19/Q18 gates are at zero; Q12 has no collector supply. D9/D19 are at zero bias and only act as large-signal limiters.

## 3.5 Switching in Transmit (TX)

**Common actions (same for both bands)**

- GPIO6 = 0: the RX main rail drops → D15/D16 lose bias and turn off, both LNAs lose power, D13/D14 turn off.
- GPIO5 = 1: VC3 comes up →
  - VC3 → R135 470 Ω → L26 2.2 µH → RX common node, **D9/D19 forward biased at about 15 mA**, shorting the RX common node to ground for RF. Any TX energy that leaks through D15/D16 is absorbed here;
  - U15 is powered and the APC starts working;
  - U4/U5 get their supply.

**UHF transmit (GPIO3 = 1)**: the UHF-TX rail (U4 output, about 4.3–5.1 V) drives five paths at once:

| Path | DC path | RF role |
|---|---|---|
| ① Pre-driver | R39 10 Ω → D12 → L21 14 nH → Q12 collector | Powers Q12 and switches L21 in (collector shunt inductance becomes 12.3 nH) |
| ② Interstage | R14 330 Ω → L15 → D3∥D4 → L14 → Q6 → ground | D3/D4 conduct; C60 1 nF shorts L16 35 nH, so the interstage becomes direct-coupled |
| ③ Return transistors | Rail → Q4, Q6 bases | Q4, Q6 saturate and provide the ground return for ② and ④ |
| ④ LPF input switch | Rail → R7 2.2 Ω → Q3 (P-MOS) → R8 330 Ω → L33 → D17∥D18 → L7 36 nH → Q4 → ground | PA drain → C26 → D17/D18 → UHF LPF input |
| ⑤ LPF output switch | Q3 drain → R10 150 Ω → L4 18 nH → D23 → D20 → L30 1 µH → Q16 → ground | UHF LPF output → C15 → D23 → D20 → C8 → antenna |

Why UHF needs four transistors: the UHF low-pass filter has DC blocks at both ends (C18 and C15, 470 pF each), so the diodes before and after it each need their own DC return, hence the two return transistors Q4 and Q16. Q3 is biased by the R9 47 k / R11 4.7 k divider so that Vgs ≈ −0.91 × rail voltage; it only turns on once the rail exceeds about 1 V, which keeps the bias of diode groups ④ and ⑤ in step with the rise and fall of the UHF-TX rail (Q3's exact design intent is inferred).

**VHF transmit (GPIO2 = 1)**: the VHF-TX rail (U5 output, about 5.2–6.0 V) drives only two paths:

| Path | DC path | RF role |
|---|---|---|
| ① Pre-driver | R43 220 Ω → D11 → L20 100 nH → Q12 collector | Powers Q12; D12 in the L21 path is off, so the collector shunt inductance = L20 100 nH |
| ② Series string | R17 100 Ω → L34 100 nH → D25 → L10 → L8 → L6 → D24 → D21 → antenna node → L1 18 nH → L32 1 µH → ground | One current string opens the LPF input (D25) and output (D24, D21) at the same time |

The VHF low-pass filter has three series inductors in the middle, which are DC-continuous, so one series loop returning to ground through L32 1 µH at the antenna connector is enough and no return transistor is needed. The interstage D3/D4 are at zero bias and the signal goes through L16.

**Isolation between bands**: during UHF transmit, D11, D25, D24 and D21 are at zero bias; during VHF transmit, D12, D3/D4, D17/D18 and D23/D20 are at zero bias. At the antenna node the D21 cathode and the D20 cathode (through C8) are always tied together; the unselected branch is isolated by the small junction capacitance of its zero-biased diodes, and on large negative half-cycles they rectify into reverse self-bias, making them even harder to turn on.

## 3.6 PTT Sequence (the order the hardware needs)

**PTT pressed**:
1. GPIO6 = 0 (drop the RX main rail first).
2. GPIO5 = 1 (VC3 up, D9/D19 short the RX input, U15 powered).
3. Keep the band GPIO = 1 (TX band rail up, PIN diodes conduct).
4. Write VRAMP; the APC node rises slowly through R152 2.2 k / C57 10 µF (time constant about 22 ms), so power ramps up.

**PTT released**:
1. **Write VRAMP back to 0 first**, so the still-powered U15 actively discharges C57 (about 22 ms); see [06 APC, section 6.5](06-apc-power-control.md).
2. GPIO5 = 0, VC3 drops, the TX band rail and all TX PIN diodes turn off, and D9/D19 release.
3. GPIO6 = 1, the RX main rail returns and D15/D16 conduct again.
