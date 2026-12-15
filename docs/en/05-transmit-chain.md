# 05 Transmit Chain

```
BK4829 PAOUT (pin 17)
  → C167 15pF → Q12 (2SC3356) base, R44 33k collector-base feedback bias
  → Q12 collector: shunt tuning inductance switched by band (VHF: L20 100nH; UHF: L20∥L21 ≈ 12.3nH)
  → C68 10pF → Q19 (2SK3078A) gate, R28 100Ω gate resistor, gate bias from APC
  → Q19 drain: feed L35 560nH → L28 82nH → PA supply; C61 470pF DC-blocked output
  → Interstage: C52 22pF shunt + L16 35nH series (VHF); on UHF, C60 + D3/D4 bypass L16
  → C46 1nF → L13 10nH → Q18 (RD02LUS2) gate, R12 47Ω gate resistor, gate bias from APC
  → Q18 drain: C24 30pF + C28 10pF shunt, L9 45nH shunt tuning (C153 AC ground) → L29 320nH → PA supply
  ├─ C26 100pF → D17∥D18 → UHF elliptic LPF → C15 → D23 → D20 → C8 ┐
  └─ L11 18nH → C39 68pF/C36 15pF → C41 → D25 → VHF elliptic LPF → D24 → D21 ┴→ antenna node
       Antenna node (C7 2.2pF to GND) → L1 18nH → J1; L32 1µH to GND (DC return + ESD bleed)
```

## 5.1 Three Amplifier Stages Shared by Both Bands

The three amplifier transistors, their gate bias and drain supply are fully shared by both bands. The bands differ in four places: the BK4829 PAOUT drive gain (set per band by firmware, about 15 dB apart; see [07 Firmware Verification, 7.4](07-firmware-verification.md)), the Q12 collector inductance, whether the interstage L16 is bypassed, and the two output low-pass filters.

## 5.2 Q12 Pre-Driver

- DC: Q12 collector current can only enter through D11 (VHF) or D12 (UHF). The diode is forward biased by Q12's own collector current, so one part does both power feed and path selection.
- AC: the bottom of L20 is always AC-grounded through C96 (across D11) + C95; the bottom of L21 is AC-grounded through C81 only when D12 conducts. So the collector's shunt inductance to ground is:
  - VHF: L20 = 100 nH;
  - UHF: L20∥L21 ≈ 12.3 nH.
- These inductances resonate with roughly 10 pF at the collector (C68 10 pF in series with the Q19 input capacitance, plus the Q12 output capacitance): 100 nH gives about 160 MHz and 12.3 nH gives about 450 MHz, **right in the two bands**. So this is a band-switched interstage parallel resonance (a tuned load), not "halving the choke". The exact resonance depends on the 2SK3078A input capacitance and is an estimate.
- Bias: R44 33 k collector-base feedback. The operating points differ between bands mainly because of R43 220 Ω versus R39 10 Ω. Estimated for VC3 = 7.4–8.4 V and hFE = 80–180, the Q12 collector current is about 7–17 mA on UHF and 6–11 mA on VHF.

## 5.3 Interstage (Q19 → Q18)

- VHF: D3/D4 at zero bias; the signal goes through series L16 35 nH (about j32 Ω at 145 MHz) and shunt C52 22 pF (about −j50 Ω), forming an L-match.
- UHF: D3/D4 conduct at about 10–13 mA, C60 1 nF shorts L16, C52 22 pF is about −j17 Ω to ground at 435 MHz, and L13 10 nH with the Q18 input capacitance completes the match.
- The Q19 drain feed L35 560 nH is a true choke (about j510 Ω at 145 MHz).

## 5.4 Output and Low-Pass Filters

- Q18 drain: C24 + C28 total 40 pF to ground; L9 45 nH, AC-grounded through C153, is a shunt inductor (resonance about 120 MHz). L29 320 nH is the actual feed choke.
- UHF LPF (7th-order elliptic): shunt C 10 / 10 / 10 / 3.3 / 1 pF; series L5 18 nH∥C17 1 pF, L2 25 nH∥C179 1 pF, L3 25 nH∥C13 1 pF. Notches at about 1.19 / 1.0 / 1.0 GHz suppress the region between the 2nd and 3rd harmonics; cutoff on the order of 600 MHz.
- VHF LPF (7th-order elliptic): shunt C39 68 pF, C36 15 pF, C29 15 pF, C30 18 pF; series L10 25 nH∥C32 15 pF, L8 29 nH∥C31 10 pF, L6 36 nH∥C21 10 pF. Notches at about 260 / 296 / 265 MHz, right on the 2nd harmonic at 290 MHz.
- The unselected branch still hangs on the drain: during VHF transmit, the UHF branch's C26 + L33 (bottom of L33 AC-grounded through C33 470 pF), and during UHF transmit, the VHF branch's L11 + C39/C36, are both in parallel with the drain and form part of the match.
- The inductor values are "air-core coils, estimated from turn count". Measure the real filter response with a network analyser.
