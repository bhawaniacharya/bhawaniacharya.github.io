# Power module Prototype B

Open `Power_Module_Prototype_B.kicad_pro` in KiCad 10.0.5 or later. Native schematic and four-layer PCB are included with project-local libraries. This is a bench prototype CAD revision, not measured hardware validation.

## Implemented revision

- STPS5H100B replaces the SQJ479EP MOSFET. D2 anode/pin 1 connects to VIN_FUSED; cathode/pin 2/tab connects to VIN_PROTECTED; pin 3 is NC. Gate Zener, pull-up and pull-down removed. Cathode copper area provides heat spreading.
- Revised source values: 1uH input inductor, two 47uF/100V electrolytics, two 10uF/100V 2220 ceramics, and the PDF output capacitor bank. L2 ordering code corrected to XAL7070-102MEC.
- C109 in the supplied PDF was between output and FB. The user delegated correction: B's C9 is 47uF output-to-PGND. FB now connects only to the divider and U1.16.
- R1=100k from EXTCOMP to VDDA selects internal compensation; old external compensation RC network removed. PDF 0-ohm option links are implemented as direct connections.
- T2A/125VDC 0454002.MR fuse and SM8S33CA-Q TVS reflect the supplied PDF. `PDF_to_Prototype_B.csv` maps every source reference to the standalone board references.
- Three 47uF, one 4.7uF and one 100nF output capacitors: 145.8uF nominal before bias/tolerance effects.

## Verification

ERC_final.json / ERC_final.rpt: zero reported errors or warnings.
DRC_final.json: zero violations, zero unconnected items, zero schematic parity issues, with copper zones refilled and saved.
Final_verification.json: 77 independent static checks, including LM70880 pin functions, diode polarity/NC pad, revised values, every numbered PCB pad, quiet ground, feedback, Kelvin sensing, MPN agreement, and report checks. File hashes identify the checked schematic/board/BOM.
All reports are directly in this folder; there is no separate checks or verification subfolder. No new DRC/ERC exclusions were added to obtain a pass.

## Scope and remaining physical checks

18-32V controlled bench input; approximately 5.106V nominal output; 5A design target. Estimate roughly 1W diode dissipation near maximum intended input current, not a measured result. Do not infer automotive load-dump, EMC, thermal, or control-loop qualification from clean CAD checks.

R7=0 ohm follows the PDF. There is no intentional RC damping resistance; measure startup/hot-plug and input-filter interaction. Internal compensation and the changed capacitor bank require load-step/loop-stability verification. Measure effective MLCC capacitance, output ripple and diode/controller/inductor temperatures before sustained full-load use.

BOM rows containing purchase specifications rather than a unique MPN still need purchasing selection. In particular C10/C12 require 47uF, 100V, 10mm-diameter, 5mm-pitch radial parts, suitable ripple/ESR, and a height check. Several commodity resistor/jumper/capacitor rows use explicit package/value specifications. Review the selected parts and the retained U1 custom land pattern with the assembler/fabricator before ordering.

Board: 88 x 56mm, four copper layers, nominal 1.6mm stackup; outer copper 70um, inner copper 35um; 0.2mm plated thermal holes. Fabricator capability and stackup acceptance must be confirmed. Gerber/drill files are supplied as a bench fabrication candidate ZIP, not a hardware qualification release.

## Reproduction

The `sources` folder records deterministic generation, routing and checking. The schematic uses the earlier connected power-sheet layout, with wired input, output and control networks. `connect_schematic.py` preserves every B component UUID and all named pin connections; `connected_reference.json` records the verified pre-layout connectivity and PCB hash. Generation overwrites only this project copy. Order: create_project.py; create_board.py (KiCad Python); export netlist.xml; route.py (Python + NumPy); apply_routes.py (KiCad Python); finalize.py; clean_assembly.py; assembly_labels.py; connect_schematic.py; re-export netlist.xml; CLI ERC; CLI DRC with --refill-zones --save-board --schematic-parity; validate_design.py. Re-export drawings and fabrication files after any edit. On macOS, KiCad DRC must have normal GUI-service access for zone refill.

Sources: ST https://www.st.com/resource/en/datasheet/stps5h100.pdf ; TI https://www.ti.com/lit/gpn/lm70880-q1 ; Coilcraft https://www.coilcraft.com/en-us/products/power/high-voltage-inductors/xal/xal7070/xal7070-102/

Reference PDF: Desktop/Kicad_Thesis/Corrected_Rev_B/CAN_HAT_Project.pdf
Reference PDF SHA256: 299772a3db72d6c3fc87e23f67e43ea0b29f995f9e16ac6d968690dab1b4d7d7
