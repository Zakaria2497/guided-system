# MPU6050 Guided Missile System - Quick Start Guide

## 🚀 Project Overview

University project demonstrating a guided missile system using ESP32 and MPU6050 sensor with real-time visualization.

## 📋 Hardware Requirements

- **ESP32** (NodeMCU-32S or compatible)
- **MPU6050** 6-axis accelerometer/gyroscope sensor
- **USB Cable** for ESP32
- **Jumper Wires**

## 🔌 Wiring Connections

```
MPU6050  →  ESP32
-----------------------
VCC      →  3.3V
GND      →  GND
SCL      →  GPIO 22
SDA      →  GPIO 21
```

## ⚙️ Initial Setup

### 1. Build the Project

```bash
cd /home/zakaria/Documents/PlatformIO/Projects/Guided-System
platformio run
```

### 2. Check ESP32 Connection

```bash
ls -la /dev/ttyUSB0
```

Expected output: `crw-rw----+ 1 root dialout 188, 0 ...`

If not found, try:

```bash
sudo rmmod ch341 && sudo modprobe ch341
sleep 2
ls -la /dev/ttyUSB0
```

### 3. Upload Code to ESP32

```bash
platformio run --target upload
```

**Note:** If upload fails with "port busy", hold the **BOOT button** on ESP32 during upload.

---

## 🔧 Troubleshooting: Port Issues

### Reset Serial Port (If Busy or Not Working)

```bash
# Kill all processes using the port
sudo fuser -k /dev/ttyUSB0

# Reload USB driver
sudo rmmod ch341 && sudo modprobe ch341
sleep 2

# Verify port is available
ls -la /dev/ttyUSB0
```

### Fix BRLTTY Interference (One-time fix)

If you get "device disconnected" errors:

```bash
sudo systemctl stop brltty-udev.service
sudo systemctl mask brltty-udev.service
sudo systemctl stop brltty.service
sudo systemctl disable brltty.service
```

### Reconnect ESP32

1. Unplug ESP32 USB cable
2. Wait 2 seconds
3. Plug back in
4. Run: `ls -la /dev/ttyUSB0`

---

## 📊 Data Visualization Options

### Option 1: Advanced Dashboard (RECOMMENDED) 🎯

**Features:** 6-panel control center with attitude indicator, compass, altimeter, speedometer, 3D trajectory, and telemetry

```bash
# Clear any processes using the port
sudo pkill -9 python3.10
sudo fuser -k /dev/ttyUSB0
sleep 2

# Press RESET button on ESP32, then run:
python3.10 /home/zakaria/Documents/PlatformIO/Projects/Guided-System/dashboard.py
```

**Displays:**

- Attitude Indicator (pitch/roll)
- Heading Indicator (yaw/compass)
- Altimeter (altitude gauge)
- Velocity (speedometer)
- 3D Flight Trajectory
- Real-time Telemetry Panel

---

### Option 2: 3D Missile Simulation 🚀

**Features:** Interactive 3D missile model with moving fins

```bash
# Clear the port
sudo fuser -k /dev/ttyUSB0
sleep 1

# Press RESET on ESP32, then run:
python3.10 /home/zakaria/Documents/PlatformIO/Projects/Guided-System/missile_sim.py
```

**Shows:**

- 3D missile body (gray cylinder + red nose cone)
- 4 color-coded control fins
- Fins deflect based on gyroscope data
- Real-time orientation (roll, pitch, yaw)

---

### Option 3: Simple Graph Visualizer 📈

**Features:** 6 real-time graphs showing raw sensor data

```bash
# Clear the port
sudo fuser -k /dev/ttyUSB0
sleep 1

# Press RESET on ESP32, then run:
python3.10 /home/zakaria/Documents/PlatformIO/Projects/Guided-System/visualizer.py
```

**Shows:**

- Acceleration X, Y, Z graphs
- Gyroscope X, Y graphs
- Temperature graph

---

### Option 4: Simple Serial Monitor 📟

**Features:** Raw text output in terminal

```bash
# Using Python script
python3 /home/zakaria/Documents/PlatformIO/Projects/Guided-System/monitor.py

# OR using direct serial read
stty -F /dev/ttyUSB0 115200 && cat /dev/ttyUSB0
```

**Press Ctrl+C to exit**

---

## 📟 Viewing Terminal Output

To see raw sensor data in terminal (like you saw yesterday), use any of these methods:

### Method 1: Python Monitor Script (Recommended)

```bash
# Clear port if needed
sudo fuser -k /dev/ttyUSB0
sleep 1

# Run monitor
python3 /home/zakaria/Documents/PlatformIO/Projects/Guided-System/monitor.py
```

### Method 2: Direct Serial Read

```bash
# Set baud rate and read
stty -F /dev/ttyUSB0 115200 && cat /dev/ttyUSB0
```

### Method 3: PlatformIO Monitor (Most Reliable)

```bash
# Using PlatformIO's built-in monitor
~/.platformio/penv/bin/pio device monitor --port /dev/ttyUSB0 --baud 115200
```

**Note:** If the above methods don't show data, use PlatformIO monitor - it's the most reliable option.

### Expected Output:

```
MPU6050 Guided System - Starting...
Initializing MPU6050...
MPU6050 Found!
Accelerometer range: +-8G
Gyro range: +- 500 deg/s
Filter bandwidth: 21 Hz

=== System Ready ===

Accel X:0.12 Y:-0.05 Z:9.78 m/s² | Gyro X:0.01 Y:-0.02 Z:0.00 rad/s | Temp:25.3°C
Accel X:0.14 Y:-0.03 Z:9.80 m/s² | Gyro X:0.00 Y:-0.01 Z:0.01 rad/s | Temp:25.4°C
...
```

### 🔍 Port Detection (Important!)

**Does the port change after restart?**

Usually **NO**, but sometimes **YES**. Here's when it changes:

**Port stays `/dev/ttyUSB0` when:**

- ✅ Simple reboot or ESP32 reset
- ✅ Unplug/replug the same ESP32
- ✅ Only one USB serial device connected

**Port may change to `/dev/ttyUSB1`, `/dev/ttyUSB2`, etc. when:**

- ⚠️ Multiple USB serial devices connected (Arduino, another ESP32, etc.)
- ⚠️ Connect ESP32 to different USB port
- ⚠️ Driver reload while device is plugged in
- ⚠️ System didn't cleanly release the previous port

**How to check current port:**

```bash
# List all USB serial devices
ls -la /dev/ttyUSB*

# Find ESP32 specifically (shows which device number)
dmesg | tail -20 | grep ttyUSB

# Or check USB devices
lsusb | grep -i "CH340\|CP210\|FTDI\|Silicon"
```

**If port changed to /dev/ttyUSB1 or higher:**

```bash
# Replace /dev/ttyUSB0 with your actual port
~/.platformio/penv/bin/pio device monitor --port /dev/ttyUSB1 --baud 115200
```

**Best Practice:** Always check `ls -la /dev/ttyUSB*` before connecting to ensure you're using the correct port.

**Tips:**

- Press **RESET button** on ESP32 if no data appears
- Only **one program** can access the serial port at a time
- Press **Ctrl+C** to stop monitoring
- Data updates every 100ms (10 times per second)

---

## 🎮 Complete Workflow

### Starting from Scratch

```bash
# 1. Navigate to project
cd /home/zakaria/Documents/PlatformIO/Projects/Guided-System

# 2. Check ESP32 connection
ls -la /dev/ttyUSB0

# 3. Build and upload (if code changed)
platformio run --target upload

# 4. Reset ESP32 (press RESET button physically)

# 5. Launch dashboard
python3.10 dashboard.py
```

### Quick Restart (ESP32 Already Programmed)

```bash
# 1. Kill all processes and reset port
sudo pkill -9 python3.10
sudo fuser -k /dev/ttyUSB0
sleep 2

# 2. Press RESET button on ESP32

# 3. Start visualizer
python3.10 dashboard.py
```

---

## 🐛 Common Issues & Solutions

### Issue: "Port /dev/ttyUSB0 busy or doesn't exist"

**Solution:**

```bash
sudo fuser -k /dev/ttyUSB0
sudo rmmod ch341 && sudo modprobe ch341
```

### Issue: "No data showing in visualizer"

**Solution:**

1. Press **RESET button** on ESP32
2. Check LED is blinking on ESP32
3. Verify wiring connections
4. Check MPU6050 is connected properly

### Issue: "Failed to find MPU6050 chip"

**Solution:**

- LED will blink fast = MPU6050 not detected
- Check all 4 wires (VCC, GND, SCL, SDA)
- Ensure VCC connected to **3.3V** (not 5V)
- Try different I2C pins or MPU6050 module

### Issue: "Upload failed"

**Solution:**

- Hold **BOOT button** during upload
- Close Serial Monitor if open
- Check USB cable supports data transfer

### Issue: "Module ch341 is in use"

**Solution:**

```bash
sudo pkill -9 python3.10
sudo fuser -k /dev/ttyUSB0
sleep 2
sudo rmmod ch341 && sudo modprobe ch341
```

### Issue: "Visualizers not showing data (but PlatformIO monitor works)"

**Why this happens:**

- Python scripts may not properly initialize the serial connection
- ESP32 sends data once at startup, scripts may miss it
- Buffer or timing issues with pyserial library
- PlatformIO monitor has better serial handling

**Solution (3 steps):**

```bash
# Step 1: Clear port completely
sudo fuser -k /dev/ttyUSB0
sleep 2

# Step 2: Start your visualizer
python3.10 dashboard.py
# (or missile_sim.py or visualizer.py)

# Step 3: IMMEDIATELY press RESET button on ESP32
# This sends fresh data to the newly opened connection
```

**Alternative: Update scripts to auto-reset (Advanced)**

If visualizers still don't work, modify the Python scripts to add DTR/RTS reset:

```python
# Add after: ser = serial.Serial(...)
ser.setDTR(False)
time.sleep(0.1)
ser.setDTR(True)
time.sleep(2)  # Wait for ESP32 to boot
```

**Quick Fix: Use PlatformIO monitor instead**

If visualizers continue to fail, use the terminal monitor which always works:

```bash
~/.platformio/penv/bin/pio device monitor --port /dev/ttyUSB0 --baud 115200
```

---

## 📁 Project Files

```
Guided-System/
├── src/
│   └── main.cpp              # ESP32 firmware (MPU6050 reader)
├── platformio.ini            # PlatformIO configuration
├── dashboard.py              # Advanced 6-panel dashboard
├── missile_sim.py            # 3D missile simulation with fins
├── visualizer.py             # Simple 6-graph visualizer
├── monitor.py                # Serial monitor script
└── README.md                 # This file
```

---

## 💡 Tips for Best Experience

1. **Always press RESET** on ESP32 after starting visualizer
2. **Run only ONE visualizer** at a time (port conflict)
3. **Use Python 3.10** for best compatibility: `python3.10 script.py`
4. **Tilt/rotate sensor slowly** for smooth visualization
5. **Close visualizer window** or press Ctrl+C to exit cleanly

---

## 🎓 University Project Notes

### What This Demonstrates

- Real-time sensor data acquisition
- I2C communication protocol
- Inertial Measurement Unit (IMU) usage
- Data visualization techniques
- Embedded systems programming
- Control system simulation

### Sensor Data Collected

- **Acceleration** (X, Y, Z) in m/s²
- **Gyroscope** (X, Y, Z) in rad/s
- **Temperature** in °C
- **Orientation** (Roll, Pitch, Yaw) calculated

### Applications

- Missile guidance systems
- Drone stabilization
- Robotics orientation tracking
- Motion detection systems
- Aerospace control systems

---

## 📞 Quick Command Reference

```bash
# Check connection
ls -la /dev/ttyUSB0

# Reset port
sudo fuser -k /dev/ttyUSB0 && sudo rmmod ch341 && sudo modprobe ch341

# Build project
platformio run

# Upload to ESP32
platformio run --target upload

# Run dashboard
python3.10 dashboard.py

# Run missile sim
python3.10 missile_sim.py

# Run simple graphs
python3.10 visualizer.py

# Simple monitor
python3 monitor.py
```

---

## ✅ Success Indicators

**Hardware Working:**

- ESP32 blue LED blinks briefly every 100ms
- MPU6050 has power (may have small LED)

**Software Working:**

- Dashboard opens with 6 panels
- Numbers update in telemetry
- Instruments respond to sensor movement

**Sensor Working:**

- Tilt sensor → acceleration values change
- Rotate sensor → gyroscope values change
- Attitude indicator responds to movement

---

## 🔥 Quick Reference (TL;DR)

### ESP32 NOT Detected Fix

```bash
# 1. Check if USB chip is detected
lsusb | grep -i "CH340\|CP210\|FTDI\|Silicon"

# 2. If detected but no /dev/ttyUSB0, reload driver
sudo rmmod ch341 && sudo modprobe ch341 && sleep 2 && ls -la /dev/ttyUSB*

# 3. If still issues, kill processes and reload
sudo pkill -9 python3.10 && sudo fuser -k /dev/ttyUSB0 2>/dev/null
sleep 2
sudo rmmod ch341 && sudo modprobe ch341 && sleep 2
ls -la /dev/ttyUSB*
```

### Upload Firmware (Use VS Code PlatformIO)

```bash
# Preferred method (from VS Code)
~/.platformio/penv/bin/pio run --target upload
```

### View Terminal Output

```bash
# Method 1: Python monitor
python3 /home/zakaria/Documents/PlatformIO/Projects/Guided-System/monitor.py

# Method 2: Direct serial
stty -F /dev/ttyUSB0 115200 && cat /dev/ttyUSB0

# Method 3: PlatformIO monitor
~/.platformio/penv/bin/pio device monitor --port /dev/ttyUSB0 --baud 115200
```

### Launch Visualizers

```bash
# Dashboard (recommended)
python3.10 dashboard.py

# 3D Missile
python3.10 missile_sim.py

# Simple graphs
python3.10 visualizer.py
```

---

**Project Status:** ✅ Complete and Functional

**Last Updated:** January 13, 2026

```

```
