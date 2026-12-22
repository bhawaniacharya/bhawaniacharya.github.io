# Fabrication specification - Power Evaluation EVAL D1

80 x 55 mm rectangular standalone BENCH PROTOTYPE. Not an automotive/production qualification release.

- 4 copper layers, top to bottom: F.Cu (L1), In1.Cu (L2 GND), In2.Cu (L3 routing), B.Cu (L4).
- Nominal finished thickness 1.6 mm, FR-4, ENIG, solder mask both sides, white top silkscreen.
- Outer copper 70 um / 2 oz finished; inner copper 35 um / 1 oz. Do not reduce copper weight without engineering review.
- Proposed dielectric thicknesses: 0.170 mm prepreg / 1.050 mm core / 0.170 mm prepreg. These sum to 1.600 mm with copper; the fabricator may propose a manufacturing-equivalent 1.6 mm stackup. No controlled impedance requirement is specified.
- Minimum design track width 0.18 mm, copper clearance 0.15 mm, via annular ring 0.125 mm, copper-to-edge 0.30 mm. Some pads are 0.5 mm pitch. Check capability for 2 oz outer copper at these clearances.
- Minimum drill 0.20 mm. Normal vias are 0.30/0.60 mm and fine escapes 0.20/0.45 mm (drill/diameter).
- **Twelve 0.20 mm drilled vias inside U101 VIN and GND solder lands MUST be filled, copper capped and planarized before ENIG.** Use the supplied `VIA_IN_PAD_COORDINATES.csv` to identify these specific holes. These are electrically plated holes; do not plug them with mask only or omit them. This process prevents solder loss into open via barrels. No blind/buried vias are used.
- Four M3 mounting holes: NPTH 3.2 mm, centers (4,4), (76,4), (4,51), (76,51) mm in KiCad board coordinates. Board outline corners are (0,0), (80,0), (80,55), (0,55). Other plated holes serve capacitors and connectors.
- Coordinates CSV uses KiCad top-left board origin with positive Y down. Gerber/Excellon files use the exporter coordinate convention (Y sign may differ); the native files and drill maps control.
- Drill files are separated PTH/NPTH. Edge.Cuts is the finished outline. The two inner layers must be included; this is not a two-layer board.
- Top paste data contains U101 segmented apertures; request a stencil/assembly-process review appropriate for its package and filled vias. Do not interpret the assembly drawing's DNP strike-through as a copper deletion.
- R114 fitted / R115 DNP is the default assembly. These footprints remain in all fabrication layers so the two modes can be compared after safely changing links.
- Include local footprint libraries when opening the KiCad project. The actual diode cathode pad is named K, with anodes 1 and 2.

Files in the fabrication ZIP: nine Gerber layers (four copper, two mask, top silk, top paste, outline), Gerber job metadata, PTH/NPTH drill files, drill maps, IPC-D-356 netlist, these manufacturing notes and via-in-pad coordinates. Assembly BOM/placement files are supplied beside the ZIP; exact part-number gaps must be resolved before assembly.

Before production: fabricator DFM/stackup confirmation, exact BOM/pad dimensions, electrical load and thermal validation, input-filter tuning, EMI/GNSS checks, and defined surge/fuse validation remain pending.
