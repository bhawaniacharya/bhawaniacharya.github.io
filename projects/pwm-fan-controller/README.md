# Temperature-controlled PWM fan system

A temperature-controlled fan system I built with a Raspberry Pi Pico for my Projektarbeit at Ravensburg-Weingarten University of Applied Sciences (RWU), under Prof. Dr.-Ing. Lothar Berger.

The Pico reads temperature and humidity from a DHT22 sensor, picks one of five fan commands (0, 25, 50, 75 or 100%) from temperature thresholds with hysteresis, drives a 12 V four-wire fan through an open-drain MOSFET interface at 25 kHz, measures the fan speed from its tachometer output, and shows temperature, humidity, fan command and RPM on a 16x2 I2C LCD. Three LEDs show the operating state. If the sensor cannot be read, the program goes to 100% fan command, lights the red LED and shows an error. A DEMO mode (GP22) steps through the five fan levels every 10 seconds.

I checked the control logic first in the Wokwi simulator, then built and tested it on a breadboard.

## What I measured

Highest recorded speed: **2,700 RPM at 100% PWM, 295 mA**. PWM frequency approximately 25 kHz at the 25%, 50% and 75% command points.

| PWM command | Speed (RPM) | Supply current (mA) |
|---|---|---|
| 0% | 0 | 10 |
| 25% | 540 | 20 |
| 50% | 1,200 | 43 |
| 75% | 1,890 | 95 |
| 100% | 2,700 | 295 |

Temperature and speed accuracy were not independently calibrated. I say that in the report too, because it is true.

## What I am not claiming

The KiCad schematic and PCB layout are done, but the board has not been manufactured, assembled or electrically tested. The DHT22 and the RPM reading have no calibrated reference measurement. The prototype ran overnight without an observed reset, but that was an observation, not a logged reliability test.

## Project files

- `docs/Temperature_Controlled_PWM_Fan_System.pdf` - the project report, 15 pages, written in a professional academic style. This replaces the original 45-page university report.
- `firmware/main.py` - the complete MicroPython firmware I ran on the Pico (227 lines).
- `hardware/kicad-draft/` - KiCad schematic and project (`schematic.png` is the schematic as an image, readable without KiCad). The PCB file in the repo is an empty shell; the layout image is in the report.
- `images/breadboard-prototype.jpg` - the breadboard with the Pico, LEDs and LCD showing "Hochschule RWU / Project Work".
- `images/testing-desk-photo.jpg` - the real prototype on my desk during testing. The LCD reads T:26.1, H:53.0%, P:80%, R:750, a snapshot from a test run, not one of the five measured operating points.
- `images/pcb-design-render.jpg` - the proposed PCB design rendered in KiCad.
- `images/pwm-50-percent.png` - oscilloscope capture at approximately 50% duty cycle.
- `images/component-development/` - component and early development photos.
- `tests/oscilloscope/` - laboratory photos and an oscilloscope recording.

## What I learned

The control logic was checked in simulation before wiring. The physical setting (LCD contrast, sensor timing, common ground) was checked before rewriting working code. All results are recorded as measured, including their limits.
