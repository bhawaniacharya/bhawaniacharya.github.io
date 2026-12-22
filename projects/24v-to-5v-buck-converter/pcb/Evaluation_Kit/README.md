# Power module evaluation kit

Power-only bench design derived from Desktop/Corrected_Rev_B.

24 V nominal input, approximately 5.1 V intended output. Fabrication release pending.

Fit exactly one selection link: R115 for MOSFET, or R116 with D102 for series-diode operation. Never populate both links. Change links only with power disconnected and capacitors discharged.

The unselected MOSFET can remain mounted because its downstream selection link isolates that branch.

No CAN, RTC or Raspberry Pi interface is included.

## Corrections required during extraction

The Desktop source netlist separates U101 SW4 (pin 5) from SW1–SW3 (pins 20–22). The evaluation kit joins them. C109 47uF was connected from output to FB in that source. The evaluation kit reconnects C109 to GND as an output capacitor. Source files remain unchanged.

R115 is the MOSFET selection link (default fitted). R116 and D102 are the diode alternative (default DNP). The shared upstream TVS remains bidirectional.
