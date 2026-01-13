#!/usr/bin/env python3
import serial
import time

try:
    ser = serial.Serial('/dev/ttyUSB0', 115200, timeout=1)
    print("Connected to ESP32 at /dev/ttyUSB0")
    print("Press Ctrl+C to exit\n")
    time.sleep(2)  # Wait for connection
    
    while True:
        if ser.in_waiting > 0:
            line = ser.readline().decode('utf-8', errors='ignore').strip()
            if line:
                print(line)
                
except KeyboardInterrupt:
    print("\n\nMonitor stopped")
except Exception as e:
    print(f"Error: {e}")
finally:
    if 'ser' in locals() and ser.is_open:
        ser.close()
