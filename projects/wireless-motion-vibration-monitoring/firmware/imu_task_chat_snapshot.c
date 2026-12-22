#include <stdint.h>
#include <stddef.h>
#include <stdbool.h>
// #include <unistd.h>

#include <ti/drivers/I2C.h>
#include <ti/drivers/GPIO.h>
#include "Board.h"
#include <ti/sysbios/knl/Clock.h>
#include <ti/sysbios/knl/Task.h>

#define IMU_ADDR 0x68

static I2C_Handle i2c;

/* Debugger variables */
volatile uint8_t sensorID = 0;
volatile bool sensorOK = false;
volatile bool i2cSuccess = false;

volatile int16_t axRaw, ayRaw, azRaw;
volatile int16_t imuGxRaw, imuGyRaw, imuGzRaw;
volatile int16_t tempRaw;

volatile float ax, ay, az;
volatile float imuGx, imuGy, imuGz;
volatile float temperature;

volatile uint32_t sampleCount = 0;
volatile uint32_t errorCount = 0;

#define CAL_SAMPLES 1000U
volatile uint32_t imuInitStage = 0;
volatile float imuGxBias = 0;
volatile float imuGyBias = 0;
volatile float imuGzBias = 0;

volatile float imuGxCal = 0;
volatile float imuGyCal = 0;
volatile float imuGzCal = 0;

volatile uint32_t calCount = 0;
volatile bool calibrationDone = false;

static float imuGxSum = 0;
static float imuGySum = 0;
static float imuGzSum = 0;


#define ACC_CAL_SAMPLES 1000U

volatile uint8_t accCalPosition = 0;
volatile bool accCalStart = false;
volatile bool accCalDone = true;

volatile uint32_t accCalCount = 0;
volatile uint8_t accCalMask = 0;

volatile float accMean[6] = {0};

volatile float axBias = 0.002720f;
volatile float ayBias = -0.000934f;
volatile float azBias = 0.011578f;

volatile float axScale = 0.998503f;
volatile float ayScale = 1.003197f;
volatile float azScale = 0.997826f;


volatile float axCal = 0;
volatile float ayCal = 0;
volatile float azCal = 0;

#define FILTER_ALPHA 0.05f

volatile float axGravity = 0;
volatile float ayGravity = 0;
volatile float azGravity = 0;

volatile float axDynamic = 0;
volatile float ayDynamic = 0;
volatile float azDynamic = 0;

volatile float vibrationInstant = 0;

#include <math.h>

#define RMS_WINDOW 100U

volatile float vibrationRMS = 0;
volatile float vibrationRMS_mg = 0;
volatile uint32_t rmsCount = 0;

static float rmsSum = 0;


volatile float thresholdHigh = 150.0f;
volatile float thresholdLow = 100.0f;

volatile bool vibrationAlarm = false;


#define IMPACT_THRESHOLD_G 1.8f
#define IMPACT_RELEASE_G   1.3f
#define IMPACT_DURATION    200U

volatile bool impactDetected = false;
volatile uint32_t impactCount = 0;
volatile uint32_t impactTimer = 0;

volatile float accelerationSquared = 0;
volatile float impactPeak = 0;

static bool impactArmed = true;


static bool filterInitialized = false;


static float accSum = 0;
static uint8_t activePosition = 0;
static bool accCollecting = false;



volatile uint32_t tickPeriodUs = 0;
volatile uint32_t intervalUs = 0;
volatile uint32_t minIntervalUs = UINT32_MAX;
volatile uint32_t maxIntervalUs = 0;
volatile uint32_t overrunCount = 0;
volatile uint32_t previousTick = 0;
volatile uint32_t currentTick = 0;

/* Write one register */
static bool writeReg(uint8_t reg, uint8_t value)
{
uint8_t data[2] = {reg, value};
I2C_Transaction t = {0};

t.slaveAddress = IMU_ADDR;
t.writeBuf = data;
t.writeCount = 2;

return I2C_transfer(i2c, &t);
}

/* Read one or more registers */
static bool readRegs(uint8_t reg,
uint8_t *data,
size_t length)
{
I2C_Transaction t = {0};

t.slaveAddress = IMU_ADDR;
t.writeBuf = &reg;
t.writeCount = 1;
t.readBuf = data;
t.readCount = length;

return I2C_transfer(i2c, &t);
}

/* Convert two bytes to signed 16-bit */
static int16_t convert16(uint8_t high,
uint8_t low)
{
return (int16_t)(((uint16_t)high << 8) | low);
}

void *imuMainThread(void *arg0)

{
I2C_Params params;
uint8_t data[14];
uint8_t id;

/*
GPIO_init();

GPIO_setConfig(Board_GPIO_LED0,
               GPIO_CFG_OUT_STD | GPIO_CFG_OUT_LOW);

GPIO_setConfig(Board_GPIO_LED1,
               GPIO_CFG_OUT_STD | GPIO_CFG_OUT_LOW);

*/
imuInitStage = 1;

I2C_init();
I2C_Params_init(&params);
params.bitRate = I2C_100kHz;

i2c = I2C_open(Board_I2C0, &params);
imuInitStage = 2;

if (i2c == NULL) {
while (1) {
Task_sleep(1000000U / Clock_tickPeriod);
}
}
imuInitStage = 3;

/* Reset sensor */
if (!writeReg(0x6B, 0x81)) {
 goto error;
}

Task_sleep(100000U / Clock_tickPeriod);

/* Wake up and select clock */
if (!writeReg(0x6B, 0x01)) {
 goto error;
}
imuInitStage = 4;

Task_sleep(100000U / Clock_tickPeriod);

/* Check sensor identity */
if (!readRegs(0x75, &id, 1)) {
 goto error;
}

sensorID = id;

if (sensorID != 0xA9) {
 goto error;
}

/* Configure sensor */
if (!writeReg(0x6C, 0x00) ||
!writeReg(0x1B, 0x00) ||
!writeReg(0x1C, 0x00) ||
!writeReg(0x1A, 0x05) ||
!writeReg(0x1D, 0x05) ||
!writeReg(0x19, 0x09)) {
 goto error;
}

sensorOK = true;

Task_sleep(100000U / Clock_tickPeriod);

tickPeriodUs = Clock_tickPeriod;

uint32_t periodTicks = 10000 / tickPeriodUs;
uint32_t nextTick = Clock_getTicks();

while (1) {

    currentTick = Clock_getTicks();

    if (previousTick != 0) {

        intervalUs =
            (currentTick - previousTick) *
            tickPeriodUs;

        if (intervalUs < minIntervalUs)
            minIntervalUs = intervalUs;

        if (intervalUs > maxIntervalUs)
            maxIntervalUs = intervalUs;
    }

    previousTick = currentTick;


i2cSuccess = readRegs(0x3B, data, 14);

if (i2cSuccess) {

axRaw = convert16(data[0], data[1]);
ayRaw = convert16(data[2], data[3]);
azRaw = convert16(data[4], data[5]);



if (accCalStart && !accCollecting) {

    accCalStart = false;

    if (accCalPosition < 6) {
        activePosition = accCalPosition;
        accCalCount = 0;
        accSum = 0;
        accCollecting = true;
        accCalDone = false;
    }
}

if (accCollecting) {

    if (activePosition < 2)
        accSum += ax;
    else if (activePosition < 4)
        accSum += ay;
    else
        accSum += az;

    accCalCount++;

    if (accCalCount >= ACC_CAL_SAMPLES) {

        accMean[activePosition] =
            accSum / ACC_CAL_SAMPLES;

        accCalMask |= (1U << activePosition);

        accCollecting = false;

        if (accCalMask == 0x3F) {

            float dx = accMean[0] - accMean[1];
            float dy = accMean[2] - accMean[3];
            float dz = accMean[4] - accMean[5];

            if (dx > 1.5f && dx < 2.5f &&
                dy > 1.5f && dy < 2.5f &&
                dz > 1.5f && dz < 2.5f) {

                axBias = (accMean[0] + accMean[1]) / 2;
                ayBias = (accMean[2] + accMean[3]) / 2;
                azBias = (accMean[4] + accMean[5]) / 2;

                axScale = 2.0f / dx;
                ayScale = 2.0f / dy;
                azScale = 2.0f / dz;

                accCalDone = true;
            }
        }
    }
}

axCal = (ax - axBias) * axScale;
ayCal = (ay - ayBias) * ayScale;
azCal = (az - azBias) * azScale;


/* Initialize gravity estimation */
if (!filterInitialized) {

    axGravity = axCal;
    ayGravity = ayCal;
    azGravity = azCal;

    filterInitialized = true;
}

/* Low-pass gravity estimation */
axGravity += FILTER_ALPHA *
             (axCal - axGravity);

ayGravity += FILTER_ALPHA *
             (ayCal - ayGravity);

azGravity += FILTER_ALPHA *
             (azCal - azGravity);

/* Remove gravity and slow movement */
axDynamic = axCal - axGravity;
ayDynamic = ayCal - ayGravity;
azDynamic = azCal - azGravity;

/* Instantaneous vibration magnitude squared */
vibrationInstant =
    axDynamic * axDynamic +
    ayDynamic * ayDynamic +
    azDynamic * azDynamic;



rmsSum += vibrationInstant;
rmsCount++;

if (rmsCount >= RMS_WINDOW) {

    vibrationRMS =
        sqrtf(rmsSum / RMS_WINDOW);

    vibrationRMS_mg =
        vibrationRMS * 1000.0f;

        /* Vibration alarm with hysteresis */

if (vibrationRMS_mg > thresholdHigh) {
    vibrationAlarm = true;
}
else if (vibrationRMS_mg < thresholdLow) {
    vibrationAlarm = false;
}

/* Update LEDs */

    rmsSum = 0;
    rmsCount = 0;
}



 
/* Total calibrated acceleration in g squared */
accelerationSquared =
    axCal * axCal +
    ayCal * ayCal +
    azCal * azCal;

/* Detect sudden acceleration */
if (impactArmed && impactTimer == 0 &&
    accelerationSquared >
    IMPACT_THRESHOLD_G * IMPACT_THRESHOLD_G) {

    impactCount++;
    impactTimer = IMPACT_DURATION;
    impactArmed = false;
    impactPeak = accelerationSquared;
}

/* Rearm after acceleration returns to normal */
if (impactTimer == 0 &&
    accelerationSquared <
    IMPACT_RELEASE_G * IMPACT_RELEASE_G) {

    impactArmed = true;
}

impactDetected = (impactTimer > 0);

/* Impact alarm overrides vibration alarm */
if (impactDetected) {

    if (accelerationSquared > impactPeak) {
        impactPeak = accelerationSquared;
    }

  /*   GPIO_write(Board_GPIO_LED1, 0);

    GPIO_write(Board_GPIO_LED0,
               (impactTimer / 10U) % 2U);*/

    impactTimer--;
}
else if (vibrationAlarm) {

  /*     GPIO_write(Board_GPIO_LED0, 1);
    GPIO_write(Board_GPIO_LED1, 0);*/
}
else {

  /*     GPIO_write(Board_GPIO_LED0, 0);
    GPIO_write(Board_GPIO_LED1, 1);*/

}


tempRaw = convert16(data[6], data[7]);

imuGxRaw = convert16(data[8], data[9]);
imuGyRaw = convert16(data[10], data[11]);
imuGzRaw = convert16(data[12], data[13]);

/* Acceleration in g */
ax = axRaw / 16384.0f;
ay = ayRaw / 16384.0f;
az = azRaw / 16384.0f;

/* Angular velocity in deg/s */
imuGx = imuGxRaw / 131.0f;
imuGy = imuGyRaw / 131.0f;
imuGz = imuGzRaw / 131.0f;


if (!calibrationDone) {

    imuGxSum += imuGx;
    imuGySum += imuGy;
    imuGzSum += imuGz;

    calCount++;

    if (calCount >= CAL_SAMPLES) {

        imuGxBias = imuGxSum / CAL_SAMPLES;
        imuGyBias = imuGySum / CAL_SAMPLES;
        imuGzBias = imuGzSum / CAL_SAMPLES;

        calibrationDone = true;
    }
}

if (calibrationDone) {

    imuGxCal = imuGx - imuGxBias;
    imuGyCal = imuGy - imuGyBias;
    imuGzCal = imuGz - imuGzBias;
}




/* Approximate die temperature */
temperature = tempRaw / 326.8f + 25.0f;

sampleCount++;
}
else {
errorCount++;
}

nextTick += periodTicks;

int32_t remainingTicks =
    (int32_t)(nextTick - Clock_getTicks());

if (remainingTicks > 0) {
    Task_sleep((uint32_t)remainingTicks);
}
else {
    overrunCount++;
    nextTick = Clock_getTicks();
}


}

error:
sensorOK = false;
errorCount++;

while (1) {
Task_sleep(1000000U / Clock_tickPeriod);
}
}
