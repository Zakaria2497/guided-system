# Adding PCA9685 Servo Control - Setup Guide

## 🎮 What This Adds

PCA9685 servo driver allows you to control up to 16 servos using I2C. For the guided missile system, we'll use 4 servos to control the fins based on MPU6050 data.

## 🔌 Hardware Wiring

### PCA9685 to ESP32 Connection

```
PCA9685  →  ESP32
-----------------------
VCC      →  5V (servo power)
GND      →  GND
SCL      →  GPIO 22 (same as MPU6050)
SDA      →  GPIO 21 (same as MPU6050)
V+       →  External 5-6V (for servos)
```

### Complete System Wiring

```
Component    Pin      →  ESP32
----------------------------------------
MPU6050      VCC      →  3.3V
MPU6050      GND      →  GND
MPU6050      SCL      →  GPIO 22
MPU6050      SDA      →  GPIO 21

PCA9685      VCC      →  5V
PCA9685      GND      →  GND
PCA9685      SCL      →  GPIO 22 (shared)
PCA9685      SDA      →  GPIO 21 (shared)
PCA9685      V+       →  External 5-6V power
PCA9685      GND(V+)  →  External GND

Servo 0      →  PCA9685 Channel 0 (Front fin)
Servo 1      →  PCA9685 Channel 1 (Right fin)
Servo 2      →  PCA9685 Channel 2 (Back fin)
Servo 3      →  PCA9685 Channel 3 (Left fin)
```

**Important Notes:**

- MPU6050 uses **3.3V** (not 5V!)
- PCA9685 logic can use 3.3V or 5V
- Servos need **external power** (5-6V, 2-3A recommended)
- Don't power servos from ESP32 - use external supply
- Connect external power GND to ESP32 GND (common ground)

## ⚙️ Software Setup

### Step 1: Update platformio.ini

Already done! The library has been added:

```ini
lib_deps =
    adafruit/Adafruit MPU6050@^2.2.4
    adafruit/Adafruit Unified Sensor@^1.1.7
    adafruit/Adafruit PWM Servo Driver Library@^3.0.2
```

### Step 2: Choose Your Code

Two versions available:

**Option A: MPU6050 Only (current)**

- File: `src/main.cpp`
- Reads sensor data only
- No servo control

**Option B: MPU6050 + Servo Control (new)**

- File: `src/main_with_servos.cpp`
- Reads sensor data
- Controls 4 servos based on orientation
- Active stabilization system

### Step 3: Switch to Servo Control Code

```bash
cd /home/zakaria/Documents/PlatformIO/Projects/Guided-System/src

# Backup current code
cp main.cpp main_sensor_only.cpp

# Use servo control version
cp main_with_servos.cpp main.cpp
```

### Step 4: Build and Upload

```bash
# Build
~/.platformio/penv/bin/pio run

# Upload
~/.platformio/penv/bin/pio run --target upload
```

## 🎯 How It Works

### Control System

1. **MPU6050** measures orientation (pitch, roll, yaw)
2. **Calculate Error** from desired orientation (level flight = 0°)
3. **Compute Deflection** = Error × Gain
4. **Move Servos** to deflect fins
5. **Repeat** 10 times per second

### Servo Mapping

```
Fin 0 (Front)  - Channel 0 - Pitch control (elevator)
Fin 1 (Right)  - Channel 1 - Roll control (aileron)
Fin 2 (Back)   - Channel 2 - Pitch control (elevator)
Fin 3 (Left)   - Channel 3 - Roll control (aileron)
```

### Control Law (Simplified)

```cpp
// If missile tilts right (positive roll)
→ Right fin moves up (+deflection)
→ Left fin moves down (-deflection)
→ Corrects roll to level

// If missile pitches up (positive pitch)
→ Front/Back fins deflect down
→ Brings nose down
→ Corrects to level flight
```

## 🧪 Testing Servos

### Test 1: Manual Servo Test

Create `test_servos.cpp`:

```cpp
#include <Arduino.h>
#include <Wire.h>
#include <Adafruit_PWMServoDriver.h>

Adafruit_PWMServoDriver pwm = Adafruit_PWMServoDriver(0x40);

#define SERVOMIN 150
#define SERVOMAX 600

void setAngle(uint8_t ch, int angle) {
  int pulse = map(angle, 0, 180, SERVOMIN, SERVOMAX);
  pwm.setPWM(ch, 0, pulse);
}

void setup() {
  Serial.begin(115200);
  Wire.begin();
  pwm.begin();
  pwm.setPWMFreq(50);
  Serial.println("Servo Test Ready");
}

void loop() {
  Serial.println("Center (90°)");
  for(int i=0; i<4; i++) setAngle(i, 90);
  delay(2000);

  Serial.println("Left (60°)");
  for(int i=0; i<4; i++) setAngle(i, 60);
  delay(2000);

  Serial.println("Right (120°)");
  for(int i=0; i<4; i++) setAngle(i, 120);
  delay(2000);
}
```

### Test 2: Check I2C Devices

```bash
# Install i2c-tools
sudo apt-get install i2c-tools

# Scan I2C bus
i2cdetect -y 1

# Expected output:
#      0  1  2  3  4  5  6  7  8  9  a  b  c  d  e  f
# 00:          -- -- -- -- -- -- -- -- -- -- -- -- --
# 10: -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
# 20: -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
# 30: -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
# 40: 40 -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
# 50: -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
# 60: -- -- -- -- -- -- -- -- 68 -- -- -- -- -- -- --
# 70: 70 -- -- -- -- -- -- --

# 0x40 = PCA9685
# 0x68 = MPU6050
# 0x70 = PCA9685 All Call (optional)
```

## 📊 Expected Serial Output

```
=== MPU6050 + PCA9685 Guided System ===
Initializing MPU6050...
✓ MPU6050 Found!
Accelerometer range: +-8G
Gyro range: +- 500 deg/s
Filter bandwidth: 21 Hz
Initializing PCA9685...
✓ PCA9685 Found!
Centering servos...

=== System Ready ===

Accel X:0.12 Y:-0.05 Z:9.78 m/s² | Gyro X:0.01 Y:-0.02 Z:0.00 rad/s | Orientation P:0.0° R:0.0° Y:0.0° | Fins F:0.0° L/R:0.0° | Temp:25.3°C
```

## 🔧 Tuning Parameters

### Adjust Servo Range (in code)

```cpp
#define SERVOMIN  150  // Lower = more throw
#define SERVOMAX  600  // Higher = more throw
```

### Adjust Control Gain

```cpp
float kp = 10.0;  // Higher = more aggressive correction
                  // Lower = smoother, slower correction
```

### Adjust Update Rate

```cpp
delay(100);  // 10Hz (current)
delay(50);   // 20Hz (faster response)
delay(200);  // 5Hz (slower, smoother)
```

## 🐛 Troubleshooting

### Servos not moving

1. Check external power supply (5-6V, 2A+)
2. Verify common ground connection
3. Check PCA9685 I2C address (default 0x40)
4. Test with i2cdetect command

### Servos jittering

- Reduce control gain: `kp = 5.0;`
- Add smoothing/filtering
- Check power supply stability
- Add capacitor (100-1000µF) near PCA9685

### Wrong servo direction

Flip the sign in code:

```cpp
setServoAngle(SERVO_FIN_3, -aileron_deflection);  // Add or remove minus
```

### PCA9685 not detected

- Check SCL/SDA connections
- Verify power to PCA9685
- Try different I2C address: `Adafruit_PWMServoDriver pwm = Adafruit_PWMServoDriver(0x41);`

## 🎓 Understanding the Control System

### What is Kp (Proportional Gain)?

```
Deflection = Kp × Error

If Kp = 10:
  Error = 1° → Deflection = 10°
  Error = 2° → Deflection = 20°
  Error = 3° → Deflection = 30° (max)
```

### Fin Deflection Limits

```cpp
angle = constrain(angle, -30, 30);  // ±30° max deflection
```

- Too much = stall, loss of control
- Too little = weak correction
- ±30° is typical for control surfaces

## 📈 Next Steps

### Advanced Features to Add:

1. **PID Control** - Add integral and derivative terms
2. **Complementary Filter** - Better orientation estimation
3. **Target Tracking** - Set specific pitch/roll targets
4. **Speed Control** - ESC for motor
5. **Telemetry** - Wireless data logging

## 📁 File Structure

```
Guided-System/
├── src/
│   ├── main.cpp                  # Current active code
│   ├── main_sensor_only.cpp      # MPU6050 only (backup)
│   └── main_with_servos.cpp      # MPU6050 + PCA9685 control
├── platformio.ini                # Updated with servo library
└── SERVO_SETUP.md               # This file
```

## ✅ Success Checklist

- [ ] PCA9685 wired correctly (I2C + power)
- [ ] External 5-6V power supply connected
- [ ] Common ground between ESP32 and external power
- [ ] 4 servos connected to channels 0-3
- [ ] Library installed (platformio.ini updated)
- [ ] Code uploaded successfully
- [ ] i2cdetect shows 0x40 (PCA9685) and 0x68 (MPU6050)
- [ ] Servos center on startup (3 LED blinks)
- [ ] Servos respond to sensor movement
- [ ] Serial monitor shows fin deflection angles

---

**Ready to fly!** 🚀

Your guided system now has active stabilization and control!
