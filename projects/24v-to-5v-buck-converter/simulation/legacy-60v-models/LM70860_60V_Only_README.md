# LM70860-Q1 simulation: 60 V maximum input

This file models only one input profile: 24 V nominal, rising to 60 V for
approximately 100 ms, then returning to 24 V. It contains no 100 V, 174 V or
other above-60 V case.

The power stage uses ideal complementary switches at 400 kHz with the values
from the handwritten module:

- SMBJ36A-Q approximate TVS model
- 100 uF bulk input capacitor
- 2 x 4.7 uF plus 100 nF input ceramics
- LM70860-Q1 represented by an ideal PWM stage
- 22 uH output inductor
- 2 x 22 uF plus 100 nF output capacitance
- 5 V / 2 A load

Important: this is suitable for topology and first-pass stress screening. It is
not the official encrypted/un-encrypted TI transistor/control model and does not
establish automotive or EMI compliance.
