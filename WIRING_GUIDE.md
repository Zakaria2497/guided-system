# Complete Wiring Guide - ESP32 Guided Missile System

## Hardware Components

- ESP32 (NodeMCU-32S)
- MPU6050 (6-axis IMU sensor)
- PCA9685 (16-channel servo driver)
- 4x Servo motors (for fins)
- Breadboard
- Jumper wires
- External 5-6V power supply (2-3A minimum)

---

## I2C Bus Concept

**Both MPU6050 and PCA9685 share the SAME I2C pins!**

```
ESP32 GPIO 22 (SCL) ──┬──→ MPU6050 SCL
                      └──→ PCA9685 SCL

ESP32 GPIO 21 (SDA) ──┬──→ MPU6050 SDA
                      └──→ PCA9685 SDA
```

They communicate using different I2C addresses:

- **MPU6050**: 0x68
- **PCA9685**: 0x40

---

## Breadboard Layout

```
                    Breadboard Power Rails
                    ═══════════════════════
                    + Rail (3.3V from ESP32)
                    - Rail (GND from ESP32)


     ESP32                    MPU6050                 PCA9685
  ┌─────────┐              ┌─────────┐             ┌──────────┐
  │         │              │   VCC   │──Red────────│   VCC    │──── 3.3V Rail
  │   3.3V  │──Red─────────│   GND   │──Black──────│   GND    │──┐
  │   GND   │──Black───────│   SCL   │──Yellow─────│   SCL    │  │
  │  GPIO22 │──Yellow──────│   SDA   │──Green──────│   SDA    │  │
  │  GPIO21 │──Green───────└─────────┘             │          │  │
  │         │                                       │   V+     │──│── External 5-6V
  └─────────┘                                       │   GND    │──┘
                                                    │          │
                                                    │ Ch 0-3   │──→ 4 Servos
                                                    └──────────┘
```

---

## Step-by-Step Wiring Instructions

### Step 1: Set Up Breadboard Power Rails

1. Connect ESP32 **3.3V** → Breadboard **+ (red) rail**
2. Connect ESP32 **GND** → Breadboard **- (black) rail**

### Step 2: Wire MPU6050

| MPU6050 Pin | Connection               | Wire Color   |
| ----------- | ------------------------ | ------------ |
| VCC         | Breadboard + rail (3.3V) | Red          |
| GND         | Breadboard - rail (GND)  | Black        |
| SCL         | ESP32 GPIO 22            | Yellow/White |
| SDA         | ESP32 GPIO 21            | Green/Blue   |

### Step 3: Wire PCA9685

| PCA9685 Pin | Connection                                    | Wire Color    |
| ----------- | --------------------------------------------- | ------------- |
| VCC         | Breadboard + rail (3.3V)                      | Red           |
| GND         | Breadboard - rail (GND)                       | Black         |
| SCL         | ESP32 GPIO 22 (same as MPU6050)               | Yellow/White  |
| SDA         | ESP32 GPIO 21 (same as MPU6050)               | Green/Blue    |
| V+          | External power supply + (5-6V)                | Red (thick)   |
| GND         | External power supply - AND breadboard - rail | Black (thick) |

**⚠️ CRITICAL:** PCA9685 has TWO ground connections:

- Logic GND → ESP32 GND (shares breadboard rail)
- Power GND → External supply AND ESP32 GND (common ground!)

### Step 4: Connect External Power Supply

1. External **5-6V supply positive (+)** → PCA9685 **V+** terminal
2. External **supply negative (-)** → PCA9685 **GND** terminal (next to V+)
3. **Connect external GND to breadboard - rail** (common ground)

### Step 5: Connect Servos

Connect 4 servos to PCA9685:

- **Front fin** → Channel 0
- **Back fin** → Channel 1
- **Left fin** → Channel 2
- **Right fin** → Channel 3

Each servo has 3 wires:

- **Brown/Black** = Ground (to PCA9685 ground pin)
- **Red** = Power (to PCA9685 power pin)
- **Orange/Yellow** = Signal (to PCA9685 signal pin)

---

## Visual Pin Reference

### ESP32 NodeMCU-32S

```
         ┌─────────────┐
     3V3 │●           ●│ VIN
     GND │●           ●│ GND
     D15 │●           ●│ D13
      D2 │●           ●│ D12
      D4 │●           ●│ D14
     D16 │●           ●│ D27
     D17 │●           ●│ D26
      D5 │●           ●│ D25
     D18 │●           ●│ D33
     D19 │●           ●│ D32
 [SDA]21 │●           ●│ D35
 [SCL]22 │●           ●│ D34
         └─────USB─────┘
```

### MPU6050

```
  ┌────────────┐
  │  MPU6050   │
  ├────────────┤
  │ VCC   ●──○ │ Red → 3.3V
  │ GND   ●──○ │ Black → GND
  │ SCL   ●──○ │ Yellow → GPIO 22
  │ SDA   ●──○ │ Green → GPIO 21
  │ XDA   ●    │ (not used)
  │ XCL   ●    │ (not used)
  │ AD0   ●    │ (not used)
  │ INT   ●    │ (not used)
  └────────────┘
```

### PCA9685

```
  ┌─────────────────────────────┐
  │         PCA9685             │
  ├─────────────────────────────┤
  │ VCC  ●──○ Red → 3.3V        │
  │ GND  ●──○ Black → GND       │
  │ SCL  ●──○ Yellow → GPIO 22  │
  │ SDA  ●──○ Green → GPIO 21   │
  │                             │
  │ V+   ●──○ Red → Ext 5-6V    │
  │ GND  ●──○ Black → Ext GND   │
  ├─────────────────────────────┤
  │ Ch0  [●][●][●] → Servo 1    │
  │ Ch1  [●][●][●] → Servo 2    │
  │ Ch2  [●][●][●] → Servo 3    │
  │ Ch3  [●][●][●] → Servo 4    │
  │ ...                         │
  └─────────────────────────────┘
```

---

## Power Supply Requirements

### ESP32 & Logic:

- **Voltage:** 3.3V (from ESP32 regulator)
- **Current:** ~200mA
- **Powers:** MPU6050, PCA9685 logic

### Servos:

- **Voltage:** 5-6V (from external supply)
- **Current per servo:** 500-1000mA (under load)
- **Total:** 2-4A recommended
- **Sources:** USB power bank (5V 2A), wall adapter (6V 3A), batteries (4x AA = 6V)

⚠️ **DO NOT power servos from ESP32!** It will brownout/reset.

---

## Testing Procedure

### 1. Test I2C Connection (No Servos)

Upload code and check serial monitor:

```bash
~/.platformio/penv/bin/pio run --target upload
~/.platformio/penv/bin/pio device monitor --port /dev/ttyUSB1 --baud 115200
```

**Expected output:**

```
=== MPU6050 + PCA9685 Guided System ===
Initializing MPU6050...
MPU6050 Found!
Initializing PCA9685...
PCA9685 ready!
✓ Startup OK! (3 blinks)
```

### 2. Verify I2C Addresses

Install i2c-tools:

```bash
sudo apt install i2c-tools
```

Scan I2C bus (after wiring):

```bash
i2cdetect -y 1
```

**Expected output:**

```
     0  1  2  3  4  5  6  7  8  9  a  b  c  d  e  f
00:          -- -- -- -- -- -- -- -- -- -- -- -- --
10: -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
20: -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
30: -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
40: 40 -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
50: -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
60: -- -- -- -- -- -- -- -- 68 -- -- -- -- -- -- --
70: -- -- -- -- -- -- -- --
```

- **0x40** = PCA9685 servo driver
- **0x68** = MPU6050 sensor

### 3. Test Servos (With External Power)

1. Connect external 5-6V supply to PCA9685 **V+ and GND**
2. Ensure **common ground** (external GND → breadboard - rail)
3. Plug in servos
4. Press **RESET** on ESP32
5. Watch for **3 LED blinks** = servos centering

### 4. Movement Test

Tilt the MPU6050:

- **Pitch forward** → Front/back fins deflect
- **Roll left/right** → Left/right fins deflect
- Serial shows: `Pitch: X.XX Roll: X.XX | Fins: [XX,XX,XX,XX]`

---

## Troubleshooting

### "Failed to find MPU6050 chip!"

- Check wiring: VCC, GND, SCL (GPIO 22), SDA (GPIO 21)
- Verify 3.3V power (not 5V!)
- Run `i2cdetect` to confirm 0x68 appears
- Try different jumper wires

### "Failed to initialize PCA9685!"

- Check wiring: VCC, GND, SCL (GPIO 22), SDA (GPIO 21)
- Verify I2C address 0x40 (check with `i2cdetect`)
- PCA9685 VCC must be 3.3V (logic), V+ can be 5-6V (servo power)

### Servos jitter or don't move:

- Check external power supply voltage (5-6V)
- Verify common ground (ESP32 GND = external supply GND)
- Current supply adequate? (2-3A minimum)
- Servo wires correct polarity? (Brown=GND, Red=+, Orange=Signal)

### ESP32 resets randomly:

- Servos likely powered from ESP32 → use external supply!
- Common ground missing → connect all grounds together
- Power supply too weak → use 2-3A supply

### "Port busy or doesn't exist"

```bash
# Check port
ls -la /dev/ttyUSB*

# Kill processes
sudo fuser -k /dev/ttyUSB1

# Reload driver
sudo rmmod ch341 && sudo modprobe ch341
```

---

## Wire Management Tips

1. **Color code your wires:**

   - Red = Power (3.3V or 5V)
   - Black = Ground
   - Yellow/White = SCL (clock)
   - Green/Blue = SDA (data)

2. **Keep I2C wires short** (< 20cm) to avoid signal issues

3. **Bundle I2C wires together** away from power wires

4. **Secure breadboard connections** - push wires firmly

5. **Label servos** (Front, Back, Left, Right) for easier debugging

---

## Safety Warnings

⚠️ **Never connect 5V to ESP32 GPIO pins!** (max 3.3V)

⚠️ **Always connect common ground** between ESP32 and external power

⚠️ **Don't hot-plug servos** - power off before connecting/disconnecting

⚠️ **Check polarity** before powering on (red=+, black=-)

---

## Serial Port Configuration

Current port: **/dev/ttyUSB1**

Update in [platformio.ini](platformio.ini):

```ini
upload_port = /dev/ttyUSB1
monitor_port = /dev/ttyUSB1
```

If port changes, find new port:

```bash
ls -la /dev/ttyUSB*
```

---

## Next Steps

1. ✓ Wire MPU6050 to breadboard
2. ✓ Wire PCA9685 to breadboard (share I2C pins)
3. ✓ Connect external power supply to PCA9685
4. ✓ Connect 4 servos to channels 0-3
5. ✓ Verify common ground connection
6. ✓ Upload code and test
7. ✓ Tune control parameters if needed

**Good luck with your guided missile project! 🚀**
