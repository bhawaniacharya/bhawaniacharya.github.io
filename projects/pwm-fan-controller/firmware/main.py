from machine import Pin, PWM, I2C
import machine
import micropython
import dht
import time

micropython.alloc_emergency_exception_buf(100)

DHT_PIN = 1
PWM_PIN = 14
TACH_PIN = 15
RED_PIN = 16
GREEN_PIN = 17
YELLOW_PIN = 18
MODE_PIN = 22
SDA_PIN = 26
SCL_PIN = 27

PWM_FREQUENCY = 25000
PULSES_PER_REVOLUTION = 2
SENSOR_INTERVAL_MS = 2000
RPM_INTERVAL_MS = 2000
DEMO_INTERVAL_MS = 10000
HYSTERESIS = 0.5

# <24 C: 0%, 24-25 C: 25%, 25-26 C: 50%,
# 26-27 C: 75%, >=27 C: 100%.
THRESHOLDS = (24.0, 25.0, 26.0, 27.0)
FAN_LEVELS = (0, 25, 50, 75, 100)


class I2cLcd:
    EN = 0x04
    BACKLIGHT = 0x08
    RS = 0x01

    def __init__(self, i2c, address):
        self.i2c = i2c
        self.address = address
        time.sleep_ms(50)
        self._nibble(0x30)
        time.sleep_ms(5)
        self._nibble(0x30)
        time.sleep_ms(1)
        self._nibble(0x30)
        self._nibble(0x20)
        self.command(0x28)
        self.command(0x0C)
        self.command(0x06)
        self.clear()

    def _write(self, value):
        self.i2c.writeto(self.address, bytes((value | self.BACKLIGHT,)))

    def _nibble(self, value):
        self._write(value)
        self._write(value | self.EN)
        time.sleep_us(1)
        self._write(value & ~self.EN)
        time.sleep_us(50)

    def _send(self, value, mode=0):
        self._nibble((value & 0xF0) | mode)
        self._nibble(((value << 4) & 0xF0) | mode)

    def command(self, value):
        self._send(value)
        if value == 0x01 or value == 0x02:
            time.sleep_ms(2)

    def clear(self):
        self.command(0x01)

    def line(self, row, value):
        self.command(0x80 | (0x40 if row else 0x00))
        value = str(value)[:16]
        value = value + (" " * (16 - len(value)))
        for character in value:
            self._send(ord(character), self.RS)


sensor = dht.DHT22(Pin(DHT_PIN, Pin.IN, Pin.PULL_UP))
fan_pwm = PWM(Pin(PWM_PIN, Pin.OUT))
fan_pwm.freq(PWM_FREQUENCY)
tach = Pin(TACH_PIN, Pin.IN, Pin.PULL_UP)
red = Pin(RED_PIN, Pin.OUT, value=0)
green = Pin(GREEN_PIN, Pin.OUT, value=0)
yellow = Pin(YELLOW_PIN, Pin.OUT, value=0)
mode = Pin(MODE_PIN, Pin.IN, Pin.PULL_UP)

i2c = I2C(1, sda=Pin(SDA_PIN), scl=Pin(SCL_PIN), freq=100000)
lcd = None
devices = i2c.scan()
for address in (0x27, 0x3F):
    if address in devices:
        lcd = I2cLcd(i2c, address)
        break

tach_pulses = 0


def tach_irq(_pin):
    global tach_pulses
    tach_pulses += 1


tach.irq(trigger=Pin.IRQ_FALLING, handler=tach_irq)


def set_fan(percent):
    # The open-drain MOSFET stage inverts the Pico PWM signal.
    percent = max(0, min(100, int(percent)))
    electrical_duty = 100 - percent
    fan_pwm.duty_u16(round(electrical_duty * 65535 / 100))


def set_leds(percent, fault=False):
    # Green: 0/25%, yellow: 50/75%, red: 100% or fault.
    green.value(1 if not fault and percent < 50 else 0)
    yellow.value(1 if not fault and 50 <= percent < 100 else 0)
    red.value(1 if fault or percent >= 100 else 0)


def select_level(temperature, current_level):
    level = current_level
    while level < 4 and temperature >= THRESHOLDS[level]:
        level += 1
    while level > 0 and temperature < THRESHOLDS[level - 1] - HYSTERESIS:
        level -= 1
    return level


def calculate_rpm(pulses, elapsed_ms):
    if elapsed_ms <= 0:
        return 0
    return round(pulses * 60000 / (elapsed_ms * PULSES_PER_REVOLUTION))


def show_values(temperature, humidity, percent, rpm, demo):
    mode_name = "DEMO" if demo else "AUTO"
    print("{} | Temperature: {:.1f} C | Humidity: {:.1f} % | Fan: {} % | RPM: {}".format(
        mode_name, temperature, humidity, percent, rpm))
    if lcd:
        lcd.line(0, "T:{:.1f}C H:{:.0f}%".format(temperature, humidity))
        lcd.line(1, "F:{:3d}% {:4d}RPM".format(percent, rpm))


def show_error(error):
    print("Sensor reading failed:", error)
    if lcd:
        lcd.line(0, "SENSOR ERROR")
        lcd.line(1, "FAN 100% SAFE")


set_fan(100)
set_leds(100, fault=True)
print("Hochschule RWU - Project Work")
if lcd:
    lcd.line(0, "Hochschule RWU")
    lcd.line(1, "Project Work")
    time.sleep_ms(1800)
    lcd.clear()

temperature = 0.0
humidity = 0.0
fan_percent = 100
rpm = 0
automatic_level = 0
sensor_valid = False
demo_level = 0
previous_demo = False

now = time.ticks_ms()
last_sensor = time.ticks_add(now, -SENSOR_INTERVAL_MS)
last_rpm = now
last_demo = now

while True:
    now = time.ticks_ms()
    demo = mode.value() == 0

    if demo != previous_demo:
        demo_level = 0
        last_demo = now
        previous_demo = demo

    if time.ticks_diff(now, last_sensor) >= SENSOR_INTERVAL_MS:
        last_sensor = now
        try:
            sensor.measure()
            temperature = sensor.temperature()
            humidity = sensor.humidity()
            sensor_valid = True
        except Exception as error:
            sensor_valid = False
            show_error(error)

    # Sensor fail-safe has priority over AUTO and DEMO modes.
    if not sensor_valid:
        fan_percent = 100
        set_fan(fan_percent)
        set_leds(fan_percent, fault=True)
    elif demo:
        if time.ticks_diff(now, last_demo) >= DEMO_INTERVAL_MS:
            demo_level = (demo_level + 1) % 5
            last_demo = now
        fan_percent = FAN_LEVELS[demo_level]
        set_fan(fan_percent)
        set_leds(fan_percent)
    else:
        automatic_level = select_level(temperature, automatic_level)
        fan_percent = FAN_LEVELS[automatic_level]
        set_fan(fan_percent)
        set_leds(fan_percent)

    if time.ticks_diff(now, last_rpm) >= RPM_INTERVAL_MS:
        elapsed = time.ticks_diff(now, last_rpm)
        irq_state = machine.disable_irq()
        pulses = tach_pulses
        tach_pulses = 0
        machine.enable_irq(irq_state)
        last_rpm = now
        rpm = calculate_rpm(pulses, elapsed)
        if sensor_valid:
            show_values(temperature, humidity, fan_percent, rpm, demo)

    time.sleep_ms(20)
