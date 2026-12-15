# 07 Firmware Verification: PTT Sequence and GPIO Mapping

Sources:
- armel's custom UV-K1/K5 V3 firmware, uv-k1-k5v3-firmware-custom (K1/K5 V3 platform, PY32F071 + BK4829, builds `driver/bk4829.c`);
- GitHub egzumer/uv-k5-firmware-custom (K5 V1, BK4819, commit 7607f0a) as a reference; both have the same logic in the code below.

## 7.1 GPIO Mapping: Confirmed

`BK4819_ToggleGpioOut()` writes REG_33 bit `0x40 >> enum`:

| Firmware enum name | Enum value | REG_33 bit | Actual GPIO / pin | Schematic function |
|---|---|---|---|---|
| GPIO0_PIN28_RX_ENABLE | 0 | bit6 | GPIO6 / pin 28 | U8, RX main rail |
| GPIO1_PIN29_PA_ENABLE | 1 | bit5 | GPIO5 / pin 29 | Q11 → Q10, VC3 |
| GPIO3_PIN31_UHF_LNA | 3 | bit3 | GPIO3 / pin 31 | U9 / U4, UHF |
| GPIO4_PIN32_VHF_LNA | 4 | bit2 | GPIO2 / pin 32 | U6 / U5, VHF |
| GPIO6_PIN2_GREEN | 5 | bit1 | GPIO1 / pin 1 | Q1 → D5 green LED |
| GPIO5_PIN1_RED | 6 | bit0 | GPIO0 / pin 2 | Q2 → D7 red LED |

The enum names keep the BK4819 naming (the same mistake as the old schematic annotations), but the bits actually written match the BK4829 pins and the schematic netlist exactly. GPIO4 (pin 30) has no enum at all, consistent with that pin being open on the schematic.

## 7.2 Band Exclusion: Confirmed

`BK4819_PickRXFilterPathBasedOnFrequency()` always writes both bits together: below 280 MHz VHF = 1 and UHF = 0, otherwise the reverse, and both 0 when off. TX calls the same function, so RX and TX share the same pair of band-select pins, consistent with "band select is shared by RX and TX". The code never sets both bits to 1, but that is guaranteed only by the code.

## 7.3 RX/TX Exclusion: Confirmed to Rely on Firmware Write Order

- Entering transmit, `RADIO_SetTxParameters()`: the first step is `RX_ENABLE = 0`, and only then `PA_ENABLE = 1`.
- Returning to receive, `RADIO_SetupRegisters()`: `PA_ENABLE = 0` first, and only then `RX_ENABLE = 1`.
- When PTT is pressed straight from power-save, `FUNCTION_Select()` turns RX on first, but `FUNCTION_Transmit()` → `RADIO_SetTxParameters()` immediately turns RX off again before turning the PA on, so both are never 1 at the same time.
- The hardware has no interlock, so the conclusion "RX/TX exclusion is not guaranteed by hardware" holds: exclusion relies entirely on the order of these few code paths. Any rewritten firmware (including on a different MCU) must keep the same order.

## 7.4 PTT Sequence and VRAMP: Confirmed, with Two Additions

Firmware comments: REG_36<15:8> is "PA Bias output 0 ~ 3.2V", i.e. the VRAMP (pin 18) voltage ≈ bias/255 × 3.2 V; REG_36<7> is the PA-CTL output enable; REG_36<5:0> is the two-stage PAOUT gain.

**PTT pressed** (`RADIO_SetTxParameters()`):
1. `RX_ENABLE = 0`;
2. `BK4819_PrepareTransmit()` → `REG_36 = 0` (VRAMP output off, 0 V), TX chain enabled;
3. 10 ms delay;
4. Write the band-select pins;
5. `PA_ENABLE = 1` (VC3 up);
6. 5 ms delay;
7. `SetupPowerAmplifier(bias)`: write the calibrated VRAMP value;
8. 10 ms delay.

This matches the order inferred in [03, section 3.6](03-pin-diode-switching.md): VC3 comes up while VRAMP = 0, and VRAMP is applied about 5 ms later. The power ramp is done by C113, C158 and C57; the firmware does no software ramp.

**PTT released** (`RADIO_SetupRegisters()`): `SetupPowerAmplifier(0, 0)` (VRAMP = 0) → immediately `PA_ENABLE = 0` → then frequency and squelch are set, and only then `RX_ENABLE = 1`. The "VRAMP to zero first" order is confirmed, but there is **no delay** between the two steps (see [06 APC, section 6.5](06-apc-power-control.md)).

**Addition 1: PAOUT drive differs by band.** The gain field is written as 0x08 for VHF (g1 = 1, g2 = 0, commented as −14.9 dBm) and 0x22 for UHF (g1 = 4, g2 = 2, about +0.1 dBm), about 15 dB apart. So the drive level ahead of Q12 is itself switched by band; [05 Transmit Chain, 5.1](05-transmit-chain.md) lists this as one of the band differences.

**Addition 2: how power is calibrated.** Each band stores one bias value at a low, middle and high frequency; `FREQUENCY_CalculateOutputPower()` interpolates linearly by frequency, and the power level then scales it. This shows the loop does not detect RF power and power flatness comes from per-frequency calibration, consistent with section 6.3 ("current control, not power detection"). Using the formula in 6.2, each bias step raises the target drain current by about 3.2/255 × 0.89 ≈ 11 mA (ideal value, ignoring U15 output saturation).

## 7.5 BK1080 Broadcast FM and the VHF LNA: Confirmed

`FM_Start()` calls `PickRXFilterPathBasedOnFrequency(10320000)` with the comment "Disable UHF LNA, enable VHF LNA". The firmware deliberately turns on the VHF LNA for broadcast FM, confirming that the BK1080 signal is taken after the VHF LNA (see [04 Receive Chain, 4.2](04-receive-chain.md)). `FM_Start()` does not write RX_ENABLE separately; the RX main rail stays in whatever receive state it was in.

## 7.6 What Firmware Cannot Verify

Actual inductor values, PIN-diode bias currents, APC loop stability and C57 discharge time are hardware parameters that cannot be seen in firmware and still need measurement.
