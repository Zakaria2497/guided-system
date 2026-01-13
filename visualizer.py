#!/usr/bin/env python3
import serial
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from collections import deque
import re
import numpy as np

# Serial port configuration
SERIAL_PORT = '/dev/ttyUSB0'
BAUD_RATE = 115200

# Data storage (keep last 100 points)
max_points = 100
time_data = deque(maxlen=max_points)
accel_x = deque(maxlen=max_points)
accel_y = deque(maxlen=max_points)
accel_z = deque(maxlen=max_points)
gyro_x = deque(maxlen=max_points)
gyro_y = deque(maxlen=max_points)
gyro_z = deque(maxlen=max_points)
temp_data = deque(maxlen=max_points)

time_counter = 0

# Initialize serial connection
try:
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
    print(f"Connected to {SERIAL_PORT}")
except Exception as e:
    print(f"Error connecting to serial port: {e}")
    exit(1)

# Create figure with subplots
fig = plt.figure(figsize=(14, 10))
fig.suptitle('MPU6050 Guided System - Real-Time Data', fontsize=16, fontweight='bold')

ax1 = plt.subplot(3, 2, 1)
ax2 = plt.subplot(3, 2, 2)
ax3 = plt.subplot(3, 2, 3)
ax4 = plt.subplot(3, 2, 4)
ax5 = plt.subplot(3, 2, 5)
ax6 = plt.subplot(3, 2, 6)

# Configure subplots
ax1.set_title('Acceleration X', fontweight='bold')
ax1.set_ylabel('m/s²')
ax1.grid(True, alpha=0.3)

ax2.set_title('Acceleration Y', fontweight='bold')
ax2.set_ylabel('m/s²')
ax2.grid(True, alpha=0.3)

ax3.set_title('Acceleration Z', fontweight='bold')
ax3.set_ylabel('m/s²')
ax3.grid(True, alpha=0.3)

ax4.set_title('Gyroscope X', fontweight='bold')
ax4.set_ylabel('rad/s')
ax4.grid(True, alpha=0.3)

ax5.set_title('Gyroscope Y', fontweight='bold')
ax5.set_ylabel('rad/s')
ax5.set_xlabel('Time (samples)')
ax5.grid(True, alpha=0.3)

ax6.set_title('Temperature', fontweight='bold')
ax6.set_ylabel('°C')
ax6.set_xlabel('Time (samples)')
ax6.grid(True, alpha=0.3)

def parse_data(line):
    """Parse sensor data from serial line"""
    try:
        # Pattern: Accel X:0.12 Y:-0.05 Z:9.78 m/s² | Gyro X:0.01 Y:-0.02 Z:0.00 rad/s | Temp:25.3°C
        accel_match = re.search(r'Accel X:([-\d.]+) Y:([-\d.]+) Z:([-\d.]+)', line)
        gyro_match = re.search(r'Gyro X:([-\d.]+) Y:([-\d.]+) Z:([-\d.]+)', line)
        temp_match = re.search(r'Temp:([-\d.]+)', line)
        
        if accel_match and gyro_match and temp_match:
            return {
                'accel': (float(accel_match.group(1)), float(accel_match.group(2)), float(accel_match.group(3))),
                'gyro': (float(gyro_match.group(1)), float(gyro_match.group(2)), float(gyro_match.group(3))),
                'temp': float(temp_match.group(1))
            }
    except Exception as e:
        pass
    return None

def animate(i):
    """Update plots with new data"""
    global time_counter
    
    # Read serial data
    if ser.in_waiting > 0:
        try:
            line = ser.readline().decode('utf-8', errors='ignore').strip()
            data = parse_data(line)
            
            if data:
                time_counter += 1
                time_data.append(time_counter)
                
                # Store acceleration data
                accel_x.append(data['accel'][0])
                accel_y.append(data['accel'][1])
                accel_z.append(data['accel'][2])
                
                # Store gyroscope data
                gyro_x.append(data['gyro'][0])
                gyro_y.append(data['gyro'][1])
                gyro_z.append(data['gyro'][2])
                
                # Store temperature
                temp_data.append(data['temp'])
                
        except Exception as e:
            print(f"Error reading data: {e}")
    
    # Update plots if we have data
    if len(time_data) > 0:
        # Clear and redraw
        ax1.clear()
        ax2.clear()
        ax3.clear()
        ax4.clear()
        ax5.clear()
        ax6.clear()
        
        # Plot acceleration
        ax1.plot(time_data, accel_x, 'r-', linewidth=2)
        ax1.set_title('Acceleration X', fontweight='bold')
        ax1.set_ylabel('m/s²')
        ax1.grid(True, alpha=0.3)
        
        ax2.plot(time_data, accel_y, 'g-', linewidth=2)
        ax2.set_title('Acceleration Y', fontweight='bold')
        ax2.set_ylabel('m/s²')
        ax2.grid(True, alpha=0.3)
        
        ax3.plot(time_data, accel_z, 'b-', linewidth=2)
        ax3.set_title('Acceleration Z', fontweight='bold')
        ax3.set_ylabel('m/s²')
        ax3.grid(True, alpha=0.3)
        
        # Plot gyroscope
        ax4.plot(time_data, gyro_x, 'r-', linewidth=2)
        ax4.set_title('Gyroscope X', fontweight='bold')
        ax4.set_ylabel('rad/s')
        ax4.grid(True, alpha=0.3)
        
        ax5.plot(time_data, gyro_y, 'g-', linewidth=2)
        ax5.set_title('Gyroscope Y', fontweight='bold')
        ax5.set_ylabel('rad/s')
        ax5.set_xlabel('Time (samples)')
        ax5.grid(True, alpha=0.3)
        
        # Plot temperature
        ax6.plot(time_data, temp_data, 'm-', linewidth=2)
        ax6.set_title('Temperature', fontweight='bold')
        ax6.set_ylabel('°C')
        ax6.set_xlabel('Time (samples)')
        ax6.grid(True, alpha=0.3)
        
        # Add current value text
        if len(accel_x) > 0:
            ax1.text(0.02, 0.98, f'{accel_x[-1]:.2f} m/s²', transform=ax1.transAxes, 
                    verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
            ax2.text(0.02, 0.98, f'{accel_y[-1]:.2f} m/s²', transform=ax2.transAxes,
                    verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
            ax3.text(0.02, 0.98, f'{accel_z[-1]:.2f} m/s²', transform=ax3.transAxes,
                    verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
            ax4.text(0.02, 0.98, f'{gyro_x[-1]:.2f} rad/s', transform=ax4.transAxes,
                    verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
            ax5.text(0.02, 0.98, f'{gyro_y[-1]:.2f} rad/s', transform=ax5.transAxes,
                    verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
            ax6.text(0.02, 0.98, f'{temp_data[-1]:.1f} °C', transform=ax6.transAxes,
                    verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

plt.tight_layout()

# Start animation
ani = animation.FuncAnimation(fig, animate, interval=50, cache_frame_data=False)

try:
    plt.show()
except KeyboardInterrupt:
    print("\nVisualizer stopped")
finally:
    ser.close()
