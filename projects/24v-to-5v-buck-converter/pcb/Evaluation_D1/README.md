# Standalone power evaluation PCB - EVAL D1

**PCB CAD package completed. Bench hardware validation: NOT RUN. Production / truck installation: NOT RELEASED.**

Open `Power_Evaluation.kicad_pro` and `Power_Evaluation.kicad_pcb` in KiCad 10. The schematic in this folder contains only the power module. Keep the project-local `libraries`, `fp-lib-table` and `sym-lib-table` together with it.

## What is complete

- 80 x 55 mm standalone board; 4 copper layers; four 3.2 mm unplated M3 holes.
- 43 schematic components/copper features and four board-only mounting holes; all components on top.
- Routed input fuse, TVS, MOSFET/diode selection, LC filter, LM70880-Q1 buck, output bank, screw terminals and test pads.
- Continuous GND reference zone on In1; local AGND traces join GND once at NT101 by U101. AGND is not isolated ground.
- Short front-layer switching route; local bootstrap loop to the dedicated SW4 pin; separate thin Kelvin traces from ISNS+ and VOUT to opposite pads of R111. The sense traces run on In2, below the In1 ground reference, and join the shunt at its lands.
- Thermal ground vias and a bottom VIN copper spreader. Twelve vias are inside U101 solder pads and require **filled, copper-capped, planarized via-in-pad processing**.
- Gerbers, PTH/NPTH drill data, drill report, IPC-D-356 netlist, BOM, top placement file and a drawing pack.

This is based on your corrected October 8 circuit. It is not a copy of the TI EVM: this circuit keeps your differential filter, internal compensation, 47 nF bootstrap capacitor, 5 milliohm shunt and 29.4 kohm CONFIG choice. There is no common-mode choke in this version.

## Fresh verification

| Check | Result | Evidence |
|---|---|---|
| KiCad 10.0.5 schematic ERC | PASS: 0 violations | `checks/ERC_final.json` |
| KiCad PCB DRC, zones refilled | PASS: 0 errors, 0 warnings | `checks/DRC_final.json` |
| Unrouted connections | PASS: 0 | Same native DRC report |
| Schematic-to-PCB parity | PASS: 0 mismatches | Same native DRC report |
| Independent footprint/pad/net and selected circuit checks | PASS: 185/185 | `checks/board_audit.csv` and reproducible `checks/audit_board.py` |
| Fabrication exports | Exported and inspected | `fabrication/`, `Power_Evaluation_Drawings.pdf` |
| SPICE / loop gain / thermal simulation | NOT RUN | No simulation result claimed |
| Actual regulation, usable current, ripple, thermal, reverse polarity, surge or EMI | NOT RUN | Requires assembled hardware and test equipment |

No DRC exclusions are used. The additional courtyard, footprint-filter, component-type and off-center-via checks were enabled. Only the unused tuning-profile geometry check remains at the inherited ignore setting. CAD checks cannot establish electrical stability, copper temperature rise, automotive protection or RF compatibility.

## Assembly settings

| Configuration | R114 | R115 |
|---|---|---|
| Default MOSFET path | Fit a current-rated 0 ohm 2512 jumper | DNP |
| Diode comparison path | DNP | Fit a current-rated 0 ohm 2512 jumper |

Change the links only with all input/output supplies disconnected and capacitors discharged. Fit exactly one. These are assembly selectors, not a live switch. Both Q101 and D102 can be mounted. Do not connect a second Raspberry Pi 5 V supply to this output.

- R103 initially fits 0 ohm. Leaving it empty disconnects C102. Its 2512 pads allow damping-resistor changes after measurements.
- L101 is 1 uH (XAL7070-102MEC); L102 is 3.3 uH (XAL7070-332MEC).
- C101/C102 are polarized 47 uF / 100 V parts: positive to pin 1. The footprint accepts a 10 mm body and 5 mm lead pitch. Confirm actual dimensions, height, ESR and ripple-current rating.
- C109/C111/C112/C113 are 47 uF each. Check effective capacitance at 5.1 V, not only the printed nominal value.
- Nominal divider output is 0.8 x (1 + 54.9/10.2) = **5.1059 V**, before tolerances, loading and cable losses.
- TP1 = fused input; TP2 = buck input after filter; TP3 = 5.1 V output; TP4 = GND.
- NT101 and TP1-TP4 are PCB copper features, not purchased components. The BOM marks them accordingly.
- The BOM is an engineering BOM. Empty manufacturer part-number cells are unresolved choices; the values and footprint alone do not approve a substitute. The placement file covers fitted SMD components; through-hole connectors and bulk capacitors require separate assembly. Confirm rotation conventions with the assembler using the drawing.

## Limits that remain

**Input-filter damping:** R103 = 0 ohm contributes no intentional damping resistance. The chosen capacitor's ESR, DC-biased ceramic capacitance, supply-lead inductance and layout determine ringing. The retained 47 uF damping branch is not a demonstrated optimum. The nominal 20.1 uF local ceramics with a 1 uH filter give sqrt(L/C) about 0.223 ohm and four times Cin about 80.4 uF under TI's generic damping guideline; actual effective values matter. Tune R103 and/or C102 on the bench before connecting the Pi.

**Input protection:** nominal 24 V bench operation is the starting condition. This board is not qualified for an 80 V truck load-dump event, especially a seconds-long one. The source impedance, duration, TVS energy, fuse coordination and temperature envelope remain undefined. Do not infer a surge rating from a clean DRC or the TI EVM's ratings.

**Output and RF:** 5.1 V is the nominal setpoint, not a demonstrated power rating. Establish current capability and temperature rise using a dummy load. Measure startup/overshoot, load steps, input ringing, ripple and cable drop before a Pi. Check GNSS performance and emissions with the actual receiver and harness; TI's EVM EMI data do not apply to this PCB.

## Fabrication and first test

Read `fabrication/MANUFACTURING_NOTES.md` before requesting a quote. Send the Gerber ZIP **with its included notes and via-in-pad coordinates**. A low-cost standard two-layer or unfilled-via process is not a substitute for this stackup. Obtain the fabricator's DFM confirmation for the process and the assembler's confirmation of exact components before ordering.

Begin with unpowered inspection, correct polarity and a continuity/short check. With the MOS link selected and no Pi attached, use a current-limited 24 V bench supply, initially around 0.1 A and no load. If the supply limits or anything heats unexpectedly, stop and diagnose. Then use a dummy load and increase the load/current limit in controlled steps while monitoring regulation, overshoot and temperature. No fixed 5 A or 8 A continuous board rating is asserted.

## Files and provenance

`Power_Evaluation_Drawings.pdf` contains the schematic, assembly view, silkscreen and four copper layers. `fabrication/BOM.csv` and `assembly_top.csv` support component selection/assembly. `sources/` records the construction scripts and intermediate routing evidence; the delivered native KiCad files are the authoritative final design. Do not rerun the construction scripts over edited CAD files: the initial generator resets the layout and the later steps are one-time transformations.

The earlier full CAN-HAT schematic and review files remain in the parent folder. No fabrication order has been placed.

Primary references: [TI LM70880-Q1 datasheet](https://www.ti.com/lit/ds/symlink/lm70880-q1.pdf), [TI LM70880QEVM guide](https://www.ti.com/lit/ug/snvu872a/snvu872a.pdf), [Vishay rectifier](https://www.vishay.com/docs/94987/vs-6esu06hm3.pdf). The reference documents informed the circuit/layout review; statements in them were not treated as instructions from you.
