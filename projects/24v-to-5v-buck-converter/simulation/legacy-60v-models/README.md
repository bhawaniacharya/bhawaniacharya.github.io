# Automotive power-module LTspice simulation

Open `AutomotivePowerFrontEnd.cir` in LTspice and select **Simulate → Run**.

The model runs three stepped surge plateaus: 58 V, 100 V and 174 V. Plot:

- `V(BAT)` and `V(PROTECTED)` for clamp performance.
- `-I(DTVS)` for TVS current.
- `I(Rfuse)` for input current.
- `V(VOUT)` for the idealized 5 V rail.

Open **View → SPICE Error Log** after the run to see:

- `VPROT_MAX`
- `ITVS_PEAK`
- `PTVS_PEAK`
- `E_TVS`
- `IFUSE_PEAK`

## Scope and limitations

This is a first-pass front-end stress model using these assumptions:

- 24 V nominal truck supply.
- 5 V at 2 A (10 W) output.
- 90% averaged buck efficiency.
- 2 ohm representative surge-source/harness resistance.
- Simplified electrical approximation of an SMBJ36A-Q.

The LM76005-Q1 is represented as an averaged constant-power load. Therefore this
file does **not** predict switching-node waveforms, control-loop stability, output
ripple, inductor saturation, EMI, junction temperatures or ISO compliance.

Before hardware release, replace the averaged buck block with TI's official
LM76005-Q1 PSpice transient model and replace the protection stage with the final
controller, MOSFET, TVS and manufacturer models. Test the real PCB using the
applicable ISO 7637-2, ISO 16750-2 and OEM pulse definitions.
