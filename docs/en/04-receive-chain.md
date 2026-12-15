# 04 Receive Chain

## 4.1 UHF (400–470 MHz)

```
RX common ─ L12 18nH ─ C169 30pF ─┬─ Q8 base (2SC4226)
            (R20 not fitted)     C63 2.2pF to GND
                                 R19 4.7k to GND / R24 10k to collector (collector-base feedback bias)

Q8 collector ─ L17 20nH ─ R32 100Ω ─ UHF-RX rail  (C70 10nF AC ground)
   │
   C66 15pF ─┬─ L18 30nH ─ C76 3.3pF ─┬─ C82 15pF ─ D13 → combiner
          C72 2.2pF to GND (R38 not fitted) L22 13nH to GND
```

- Input: series L12 + series C169 + shunt C63 form an L-match from 50 Ω to the base, and look high-impedance at VHF (small series capacitor).
- Output: series C, series L18 + C76 (series resonance about 506 MHz), shunt L22 (shorts low frequencies). Overall it is a band-pass centred on UHF with high-pass rejection of VHF.
- Collector L17 20 nH (about j55 Ω at 435 MHz) feeds DC without a voltage drop and tunes out the output capacitance.

## 4.2 VHF (136–174 MHz)

```
RX common ─ L31 38nH ─┬─ C64 470pF ─ Q9 base (2SC4226)
                   C168 20pF to GND        R26 4.7k to GND / R29 10k collector-base feedback

Q9 collector ─ R33 100Ω ─ (C74 10nF) ─ R30 10Ω ─ VHF-RX rail
   │
   C73 20pF ─ L19 100nH ─ R41 0Ω ─┬─ C83 1nF ─ D14 → combiner
                                  └─ C170 47pF → BK1080 pin 6 FMIN
```

- Input: series L31 38 nH + shunt C168 20 pF, an L-type low-pass match (resonance about 180 MHz); C64 blocks DC.
- The collector uses a 100 Ω resistive load for wide bandwidth and stability.
- Output: C73 + L19 series resonance is about 112 MHz, covering both the VHF amateur band and FM broadcast. The BK1080 takes its signal from here, so the VHF-RX rail must be on while receiving broadcast FM.

## 4.3 Combiner

D13 (UHF) and D14 (VHF) cathodes in parallel → R45 3.3 k to ground → C101 100 pF → BK4829 LNAIN (pin 15). Only the powered branch's diode conducts (about 0.2 mA).
