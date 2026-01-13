#!/usr/bin/env python3
import serial
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import numpy as np
import re
from matplotlib.animation import FuncAnimation
from matplotlib.patches import Circle, Rectangle, Wedge, FancyBboxPatch
from collections import deque
import time

# Serial port configuration
SERIAL_PORT = '/dev/ttyUSB0'
BAUD_RATE = 115200

# Data storage
max_points = 100
time_data = deque(maxlen=max_points)
accel_data = {'x': deque(maxlen=max_points), 'y': deque(maxlen=max_points), 'z': deque(maxlen=max_points)}
gyro_data = {'x': deque(maxlen=max_points), 'y': deque(maxlen=max_points), 'z': deque(maxlen=max_points)}
trajectory_3d = {'x': deque(maxlen=200), 'y': deque(maxlen=200), 'z': deque(maxlen=200)}

# Current state
current_data = {
    'accel_x': 0, 'accel_y': 0, 'accel_z': 9.8,
    'gyro_x': 0, 'gyro_y': 0, 'gyro_z': 0,
    'roll': 0, 'pitch': 0, 'yaw': 0,
    'temp': 25, 'altitude': 0
}

time_counter = 0
velocity = {'x': 0, 'y': 0, 'z': 0}
position = {'x': 0, 'y': 0, 'z': 0}

# Initialize serial
try:
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=0.1)
    print(f"✓ Connected to {SERIAL_PORT}")
except Exception as e:
    print(f"✗ Error: {e}")
    exit(1)

def parse_data(line):
    """Parse sensor data"""
    try:
        accel_match = re.search(r'Accel X:([-\d.]+) Y:([-\d.]+) Z:([-\d.]+)', line)
        gyro_match = re.search(r'Gyro X:([-\d.]+) Y:([-\d.]+) Z:([-\d.]+)', line)
        temp_match = re.search(r'Temp:([-\d.]+)', line)
        
        if accel_match and gyro_match and temp_match:
            return {
                'accel': (float(accel_match.group(1)), float(accel_match.group(2)), float(accel_match.group(3))),
                'gyro': (float(gyro_match.group(1)), float(gyro_match.group(2)), float(gyro_match.group(3))),
                'temp': float(temp_match.group(1))
            }
    except:
        pass
    return None

def draw_artificial_horizon(ax, pitch, roll):
    """Draw attitude indicator (artificial horizon)"""
    ax.clear()
    ax.set_xlim(-1.2, 1.2)
    ax.set_ylim(-1.2, 1.2)
    ax.set_aspect('equal')
    ax.axis('off')
    
    # Sky and ground
    sky = Circle((0, 0), 1, color='#87CEEB', zorder=1)
    ground = Wedge((0, 0), 1, 180, 360, color='#8B4513', zorder=2)
    ax.add_patch(sky)
    ax.add_patch(ground)
    
    # Pitch lines
    pitch_deg = np.degrees(pitch)
    for angle in [-30, -20, -10, 0, 10, 20, 30]:
        y_pos = (angle - pitch_deg) * 0.02
        if -1 < y_pos < 1:
            width = 0.3 if angle == 0 else 0.15
            ax.plot([-width, width], [y_pos, y_pos], 'w-', linewidth=2 if angle == 0 else 1, zorder=3)
            if angle != 0:
                ax.text(width + 0.05, y_pos, f'{angle}°', color='white', fontsize=8, va='center', zorder=3)
    
    # Aircraft symbol (fixed)
    ax.plot([-0.3, -0.05], [0, 0], 'yellow', linewidth=3, zorder=4)
    ax.plot([0.05, 0.3], [0, 0], 'yellow', linewidth=3, zorder=4)
    ax.plot([0, 0], [-0.05, 0.05], 'yellow', linewidth=3, zorder=4)
    
    # Roll indicator
    roll_deg = np.degrees(roll)
    ax.text(0, -1.35, f'Roll: {roll_deg:.1f}°', ha='center', fontsize=10, fontweight='bold')
    
    # Outer circle
    circle_outer = Circle((0, 0), 1, fill=False, edgecolor='white', linewidth=2, zorder=5)
    ax.add_patch(circle_outer)
    
    ax.set_title('Attitude Indicator', fontweight='bold', fontsize=11, pad=10)

def draw_heading_indicator(ax, yaw):
    """Draw heading indicator (compass)"""
    ax.clear()
    ax.set_xlim(-1.2, 1.2)
    ax.set_ylim(-1.2, 1.2)
    ax.set_aspect('equal')
    ax.axis('off')
    
    # Compass rose
    circle = Circle((0, 0), 1, fill=False, edgecolor='black', linewidth=2)
    ax.add_patch(circle)
    
    yaw_deg = np.degrees(current_data['yaw']) % 360
    
    # Cardinal directions
    directions = ['N', 'E', 'S', 'W']
    for i, direction in enumerate(directions):
        angle = np.radians(i * 90 - yaw_deg)
        x = 0.85 * np.sin(angle)
        y = 0.85 * np.cos(angle)
        ax.text(x, y, direction, ha='center', va='center', fontsize=14, fontweight='bold',
                color='red' if direction == 'N' else 'black')
    
    # Degree marks
    for angle in range(0, 360, 30):
        rad = np.radians(angle - yaw_deg)
        x1, y1 = 0.9 * np.sin(rad), 0.9 * np.cos(rad)
        x2, y2 = 1.0 * np.sin(rad), 1.0 * np.cos(rad)
        ax.plot([x1, x2], [y1, y2], 'k-', linewidth=1)
    
    # Heading pointer
    ax.plot([0, 0], [0, 0.7], 'r-', linewidth=3)
    ax.plot([0], [0.7], 'r^', markersize=15)
    
    ax.text(0, -1.35, f'Heading: {yaw_deg:.1f}°', ha='center', fontsize=10, fontweight='bold')
    ax.set_title('Heading Indicator', fontweight='bold', fontsize=11, pad=10)

def draw_altimeter(ax, altitude):
    """Draw altimeter gauge"""
    ax.clear()
    ax.set_xlim(-1.2, 1.2)
    ax.set_ylim(-1.2, 1.2)
    ax.set_aspect('equal')
    ax.axis('off')
    
    # Gauge background
    circle = Circle((0, 0), 1, facecolor='white', edgecolor='black', linewidth=2)
    ax.add_patch(circle)
    
    # Altitude scale
    for i in range(0, 10):
        angle = np.radians(i * 36 - 90)
        x1, y1 = 0.8 * np.cos(angle), 0.8 * np.sin(angle)
        x2, y2 = 0.9 * np.cos(angle), 0.9 * np.sin(angle)
        ax.plot([x1, x2], [y1, y2], 'k-', linewidth=2)
        x_text = 0.65 * np.cos(angle)
        y_text = 0.65 * np.sin(angle)
        ax.text(x_text, y_text, f'{i}', ha='center', va='center', fontsize=10)
    
    # Needle
    altitude_norm = (altitude % 10) / 10
    needle_angle = np.radians(altitude_norm * 360 - 90)
    x_needle = 0.7 * np.cos(needle_angle)
    y_needle = 0.7 * np.sin(needle_angle)
    ax.plot([0, x_needle], [0, y_needle], 'r-', linewidth=3)
    ax.plot([0], [0], 'ko', markersize=8)
    
    ax.text(0, -1.35, f'Alt: {altitude:.1f}m', ha='center', fontsize=10, fontweight='bold')
    ax.set_title('Altimeter', fontweight='bold', fontsize=11, pad=10)

def draw_speedometer(ax):
    """Draw speedometer"""
    ax.clear()
    ax.set_xlim(-1.2, 1.2)
    ax.set_ylim(-1.2, 1.2)
    ax.set_aspect('equal')
    ax.axis('off')
    
    # Calculate speed from acceleration
    speed = np.sqrt(velocity['x']**2 + velocity['y']**2 + velocity['z']**2)
    
    # Gauge background
    circle = Circle((0, 0), 1, facecolor='lightgray', edgecolor='black', linewidth=2)
    ax.add_patch(circle)
    
    # Speed scale (0-100 m/s)
    max_speed = 100
    for i in range(0, 11):
        angle = np.radians(i * 27 - 135)  # 270 degree arc
        x1, y1 = 0.8 * np.cos(angle), 0.8 * np.sin(angle)
        x2, y2 = 0.9 * np.cos(angle), 0.9 * np.sin(angle)
        ax.plot([x1, x2], [y1, y2], 'k-', linewidth=2)
        if i % 2 == 0:
            x_text = 0.65 * np.cos(angle)
            y_text = 0.65 * np.sin(angle)
            ax.text(x_text, y_text, f'{i*10}', ha='center', va='center', fontsize=9)
    
    # Needle
    speed_norm = min(speed / max_speed, 1.0)
    needle_angle = np.radians(speed_norm * 270 - 135)
    x_needle = 0.7 * np.cos(needle_angle)
    y_needle = 0.7 * np.sin(needle_angle)
    ax.plot([0, x_needle], [0, y_needle], 'r-', linewidth=3)
    ax.plot([0], [0], 'ko', markersize=8)
    
    ax.text(0, -1.35, f'Speed: {speed:.1f} m/s', ha='center', fontsize=10, fontweight='bold')
    ax.set_title('Velocity', fontweight='bold', fontsize=11, pad=10)

def draw_3d_trajectory(ax):
    """Draw 3D flight path"""
    ax.clear()
    
    if len(trajectory_3d['x']) > 1:
        ax.plot(list(trajectory_3d['x']), list(trajectory_3d['y']), list(trajectory_3d['z']), 
                'b-', linewidth=2, alpha=0.6)
        
        # Current position marker
        ax.scatter([trajectory_3d['x'][-1]], [trajectory_3d['y'][-1]], [trajectory_3d['z'][-1]], 
                  c='red', s=100, marker='o')
        
        # Start position
        ax.scatter([trajectory_3d['x'][0]], [trajectory_3d['y'][0]], [trajectory_3d['z'][0]], 
                  c='green', s=100, marker='^')
    
    ax.set_xlabel('X (m)')
    ax.set_ylabel('Y (m)')
    ax.set_zlabel('Z (m)')
    ax.set_title('Flight Trajectory', fontweight='bold', fontsize=11)
    ax.grid(True, alpha=0.3)

def draw_telemetry(ax):
    """Draw telemetry data panel"""
    ax.clear()
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis('off')
    
    telemetry_text = f"""
    ╔═══════════════ TELEMETRY ═══════════════╗
    
    ACCELERATION
    • X: {current_data['accel_x']:>7.2f} m/s²
    • Y: {current_data['accel_y']:>7.2f} m/s²
    • Z: {current_data['accel_z']:>7.2f} m/s²
    
    ROTATION (Gyroscope)
    • X: {current_data['gyro_x']:>7.3f} rad/s
    • Y: {current_data['gyro_y']:>7.3f} rad/s
    • Z: {current_data['gyro_z']:>7.3f} rad/s
    
    ORIENTATION
    • Roll:  {np.degrees(current_data['roll']):>6.1f}°
    • Pitch: {np.degrees(current_data['pitch']):>6.1f}°
    • Yaw:   {np.degrees(current_data['yaw']):>6.1f}°
    
    SYSTEM
    • Temp: {current_data['temp']:.1f}°C
    • Time: {time_counter * 0.1:.1f}s
    
    ╚═══════════════════════════════════════╝
    """
    
    ax.text(0.5, 0.5, telemetry_text, ha='center', va='center', 
            fontfamily='monospace', fontsize=9,
            bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.8))

def update(frame):
    """Update all displays"""
    global time_counter, current_data, velocity, position
    
    # Read serial data
    if ser.in_waiting > 0:
        try:
            line = ser.readline().decode('utf-8', errors='ignore').strip()
            data = parse_data(line)
            
            if data:
                time_counter += 1
                dt = 0.1  # 100ms update rate
                
                # Update current data
                current_data.update({
                    'accel_x': data['accel'][0],
                    'accel_y': data['accel'][1],
                    'accel_z': data['accel'][2],
                    'gyro_x': data['gyro'][0],
                    'gyro_y': data['gyro'][1],
                    'gyro_z': data['gyro'][2],
                    'temp': data['temp']
                })
                
                # Update orientation
                current_data['roll'] += data['gyro'][0] * dt
                current_data['pitch'] += data['gyro'][1] * dt
                current_data['yaw'] += data['gyro'][2] * dt
                
                # Update velocity and position (simplified integration)
                velocity['x'] += data['accel'][0] * dt
                velocity['y'] += data['accel'][1] * dt
                velocity['z'] += (data['accel'][2] - 9.8) * dt  # Remove gravity
                
                position['x'] += velocity['x'] * dt
                position['y'] += velocity['y'] * dt
                position['z'] += velocity['z'] * dt
                
                current_data['altitude'] = max(0, position['z'])
                
                # Store trajectory
                trajectory_3d['x'].append(position['x'])
                trajectory_3d['y'].append(position['y'])
                trajectory_3d['z'].append(position['z'])
                
                # Store for graphs
                time_data.append(time_counter)
                accel_data['x'].append(data['accel'][0])
                accel_data['y'].append(data['accel'][1])
                accel_data['z'].append(data['accel'][2])
        except:
            pass
    
    # Update all displays
    draw_artificial_horizon(ax1, current_data['pitch'], current_data['roll'])
    draw_heading_indicator(ax2, current_data['yaw'])
    draw_altimeter(ax3, current_data['altitude'])
    draw_speedometer(ax4)
    draw_3d_trajectory(ax5)
    draw_telemetry(ax6)

# Create dashboard layout
fig = plt.figure(figsize=(16, 10))
fig.suptitle('🚀 MPU6050 GUIDED MISSILE SYSTEM - CONTROL DASHBOARD 🚀', 
             fontsize=16, fontweight='bold', color='darkblue')

# Create subplots
ax1 = plt.subplot(2, 3, 1)  # Attitude indicator
ax2 = plt.subplot(2, 3, 2)  # Heading indicator
ax3 = plt.subplot(2, 3, 3)  # Altimeter
ax4 = plt.subplot(2, 3, 4)  # Speedometer
ax5 = plt.subplot(2, 3, 5, projection='3d')  # 3D trajectory
ax6 = plt.subplot(2, 3, 6)  # Telemetry

plt.tight_layout(rect=[0, 0, 1, 0.96])

print("\n" + "="*50)
print("🚀 GUIDED MISSILE CONTROL DASHBOARD")
print("="*50)
print("✓ Attitude Indicator: Shows pitch and roll")
print("✓ Heading Indicator: Shows yaw/compass heading")
print("✓ Altimeter: Shows altitude")
print("✓ Velocity: Shows speed")
print("✓ 3D Trajectory: Flight path visualization")
print("✓ Telemetry: Real-time sensor data")
print("\nClose window to exit\n")

# Start animation
ani = FuncAnimation(fig, update, interval=100, cache_frame_data=False)

try:
    plt.show()
except KeyboardInterrupt:
    print("\n✓ Dashboard closed")
finally:
    ser.close()
