# 06 APC Transmit Power Control

## 6.1 Structure

```
VBATT ─┬─ R117∥R118∥R119 (3×0.39Ω = 0.13Ω) ─ PA supply ─→ L28/L35 → Q19 drain
       │                                          └──→ L29/L9  → Q18 drain
       │
   U15B differential amplifier (current sense)
   + input pin 5: VBATT ─ R162 150k ─┬─ R161 150k ─ R160 150k ─ GND   → V+ = 2/3·VBATT
                                     C163 470pF across the two inputs
   − input pin 6: PA supply ─ R153 150k ─┬─ R155 150k ─ R150 150k ─ pin 7 output (C173 100pF across R150)
   Output pin 7: V_I = 2 × (VBATT − V_PA supply) = 2 × 0.13Ω × I_PA = 0.26 V/A

   U15A error amplifier
   + input pin 3: VRAMP (pin 18, C113 1µF) ─ R148 10k ─┬─ R149 100k ─┬─ pin 3
                                                    C158 100nF     R156 33k to GND
               V_REF = 0.2308 × VRAMP
   − input pin 2: V_I ─ R130 10k ─ pin 2 ─ R151 1M ─ pin 1 output   (gain 100, C164 not fitted)
   Output pin 1: (C174 470pF to GND) V_O = 101·V_REF − 100·V_I

   Actuator
   pin 1 ─ R152 2.2k ─ APC node (C57 10µF + C44 10nF + C62 1nF to GND)
          ├─ R15 33k ─┬─ R12 47Ω ─ Q18 gate     V_G18 ≈ 0.59 × V_APC (R16 47k to GND, C37 10nF)
          │           R16 47k
          └─ R23 100k ─┬─ R28 100Ω ─ Q19 gate   V_G19 ≈ 0.25 × V_APC (R22 33k to GND, C65 1nF)
                       R22 33k
   U15 supply pin 8 = VC3: powered only during transmit
```

## 6.2 How It Works

1. **Sensing**: the drain currents of Q19 and Q18 both flow in from VBATT through the 0.13 Ω sense resistor. U15B is a standard four-resistor differential amplifier: the + input divider ratio is 1/3 (150 k : 300 k), the − input resistor is 150 k and the feedback is 300 k, so the common-mode voltage cancels and the output is V_I = 2 × 0.13 Ω × I_PA = **0.26 V/A**.
2. **Reference**: the BK4829 VRAMP output (pin 18) is set by the MCU through a register write. It is smoothed in two stages by C113 1 µF and R148/C158 (about 0.93 ms), then divided by 0.2308 to give V_REF.
3. **Error amplification**: U15A is a proportional amplifier with the reference on the + input and the sense signal on the − input: V_O = 101·V_REF − 100·V_I. Current too low → V_O rises → gate voltage rises → current increases; the reverse when current is too high. The feedback is negative.
4. **Steady state**: with a gain of 100, V_I ≈ V_REF at balance (about 1 % error), so

   **I_PA ≈ 0.2308 × VRAMP / 0.26 ≈ 0.89 A/V × VRAMP**

   For example, about 0.5 A at VRAMP = 0.56 V and about 1 A at 1.1 V.
5. **Actuation**: the APC node feeds gate bias to Q18 (about 0.59×) and Q19 (about 0.25×) through two dividers, so both stages are regulated together. The RD02LUS2 threshold voltage is 0.5–1.5 V (Mitsubishi datasheet).

## 6.3 This Is "Current Control", Not "Power Detection"

There is no RF detector in the loop; it regulates the total DC drain current of Q19 + Q18. Consequences:

- When the battery falls from 8.4 V to 6.8 V, the current stays the same, so output power falls with the supply voltage and efficiency;
- With a mismatched antenna, the current is held, which gives some protection, but forward and reflected power are not directly controlled;
- High / medium / low power levels and flatness across frequency come from firmware calibration tables that set different VRAMP values.

The Q12 pre-driver is outside the loop; its bias is set only by the band-rail voltage.

## 6.4 Dynamics

- Rise: dominated by R152 2.2 k × C57 10 µF ≈ 22 ms plus C113/C158 on the VRAMP side. Transmit power ramps up, which suppresses spectral splatter at key-up (key clicks).
- The dominant pole is at C57, with U15A gain of 100; C174 470 pF, C173 100 pF and C163 470 pF further reduce high-frequency gain and filter RF and ripple off the sense signal. No data on loop stability margin is available; a VRAMP step test, watching the APC node for overshoot or ringing, is recommended.
- Common-mode range: U15B + input = 2/3 VBATT, which is 5.6 V at 8.4 V, below VC3 − 1.5 V ≈ 6.9 V, meeting the BA2904 input common-mode limit; at 6.8 V it is 4.5 V versus 5.3 V, still within limits.

## 6.5 Gate-Bias Discharge When Transmit Ends

- If firmware first writes VRAMP back to 0 while U15 is still powered, U15A's output is pulled to 0 and C57 discharges through R152 2.2 k in about 22 ms.
- If GPIO5 is removed directly, U15's output stage state is undefined once VC3 drops. C57 may then only discharge through R15+R16 (80 k) in parallel with R23+R22 (133 k), about 50 k, a **time constant of about 0.5 s**. During this time the drains are still on VBATT and the gates still have bias while the earlier stages are unpowered and provide no drive; the main effect is a period of quiescent current and incomplete PA turn-off (inferred, needs measurement).
- Recommendation: on PTT release, firmware writes VRAMP = 0 first, waits about 50 ms, then removes GPIO5. On prototypes, confirm with an oscilloscope on the APC node and across R117.
- **Firmware check result (see [07 Firmware Verification](07-firmware-verification.md))**: the open-source firmware does write REG_36 = 0 (VRAMP to zero) before removing GPIO5, matching the order inferred here, but with no delay between the two register writes, so how C57 actually discharges still depends on the hardware. Both the stock and open-source firmware work this way with no known problems, so this is only something worth observing on prototypes, not something that must be changed.
