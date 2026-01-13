#!/usr/bin/env python3
import serial
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import numpy as np
import re
from matplotlib.animation import FuncAnimation

# Serial port configuration
SERIAL_PORT = '/dev/ttyUSB0'
BAUD_RATE = 115200

# Current sensor values
current_data = {
    'accel_x': 0, 'accel_y': 0, 'accel_z': 9.8,
    'gyro_x': 0, 'gyro_y': 0, 'gyro_z': 0,
    'pitch': 0, 'roll': 0, 'yaw': 0,
    'temp': 25
}

# Initialize serial connection
try:
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=0.1)
    print(f"Connected to {SERIAL_PORT}")
except Exception as e:
    print(f"Error: {e}")
    exit(1)

def parse_data(line):
    """Parse sensor data from serial line"""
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

def rotation_matrix_x(angle):
    """Rotation matrix around X axis"""
    c, s = np.cos(angle), np.sin(angle)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])

def rotation_matrix_y(angle):
    """Rotation matrix around Y axis"""
    c, s = np.cos(angle), np.sin(angle)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])

def rotation_matrix_z(angle):
    """Rotation matrix around Z axis"""
    c, s = np.cos(angle), np.sin(angle)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])

def create_missile_body():
    """Create missile body vertices"""
    # Missile body (cylinder + cone)
    body_height = 4
    body_radius = 0.3
    cone_height = 1
    
    # Body cylinder
    theta = np.linspace(0, 2*np.pi, 20)
    x_body = body_radius * np.cos(theta)
    y_body = body_radius * np.sin(theta)
    z_bottom = np.zeros_like(theta)
    z_top = np.ones_like(theta) * body_height
    
    # Cone tip
    x_tip = 0
    y_tip = 0
    z_tip = body_height + cone_height
    
    return x_body, y_body, z_bottom, z_top, x_tip, y_tip, z_tip, theta

def create_fin(angle_offset, deflection):
    """Create a single fin with deflection"""
    # Fin dimensions
    fin_length = 0.8
    fin_height = 0.6
    fin_base = 0.2
    
    # Fin position along missile body
    z_pos = 1.5
    
    # Base fin shape (before rotation)
    fin_verts = np.array([
        [0, 0, z_pos],
        [fin_length, 0, z_pos],
        [fin_length, 0, z_pos + fin_height],
        [fin_base, 0, z_pos + fin_height]
    ])
    
    # Apply fin deflection (rotation around its root)
    deflection_rad = np.radians(deflection)
    rot_deflect = rotation_matrix_z(deflection_rad)
    fin_verts = np.dot(fin_verts, rot_deflect.T)
    
    # Rotate fin to its position around missile
    rot_pos = rotation_matrix_z(angle_offset)
    fin_verts = np.dot(fin_verts, rot_pos.T)
    
    return fin_verts

def draw_missile(ax, roll, pitch, yaw, fin_deflections):
    """Draw the missile with current orientation and fin deflections"""
    ax.clear()
    
    # Create missile body
    x_body, y_body, z_bottom, z_top, x_tip, y_tip, z_tip, theta = create_missile_body()
    
    # Combine rotation matrices (roll, pitch, yaw)
    rot_x = rotation_matrix_x(roll)
    rot_y = rotation_matrix_y(pitch)
    rot_z = rotation_matrix_z(yaw)
    rotation = np.dot(rot_z, np.dot(rot_y, rot_x))
    
    # Rotate missile body
    bottom_circle = np.vstack([x_body, y_body, z_bottom]).T
    top_circle = np.vstack([x_body, y_body, z_top]).T
    tip = np.array([[x_tip, y_tip, z_tip]])
    
    bottom_rotated = np.dot(bottom_circle, rotation.T)
    top_rotated = np.dot(top_circle, rotation.T)
    tip_rotated = np.dot(tip, rotation.T)
    
    # Draw body
    for i in range(len(theta)-1):
        verts = [
            bottom_rotated[i],
            bottom_rotated[i+1],
            top_rotated[i+1],
            top_rotated[i]
        ]
        poly = Poly3DCollection([verts], alpha=0.7, facecolor='gray', edgecolor='black')
        ax.add_collection3d(poly)
    
    # Draw cone
    for i in range(len(theta)-1):
        verts = [
            top_rotated[i],
            top_rotated[i+1],
            tip_rotated[0]
        ]
        poly = Poly3DCollection([verts], alpha=0.7, facecolor='red', edgecolor='black')
        ax.add_collection3d(poly)
    
    # Draw 4 fins at 90-degree intervals with deflections
    fin_colors = ['blue', 'green', 'yellow', 'cyan']
    for i, (angle, deflection, color) in enumerate(zip([0, 90, 180, 270], fin_deflections, fin_colors)):
        fin_verts = create_fin(np.radians(angle), deflection)
        fin_rotated = np.dot(fin_verts, rotation.T)
        
        poly = Poly3DCollection([fin_rotated], alpha=0.8, facecolor=color, edgecolor='black', linewidth=2)
        ax.add_collection3d(poly)
    
    # Set plot limits and labels
    limit = 3
    ax.set_xlim([-limit, limit])
    ax.set_ylim([-limit, limit])
    ax.set_zlim([0, 6])
    ax.set_xlabel('X')
    ax.set_ylabel('Y')
    ax.set_zlabel('Z')
    ax.set_title(f'Guided Missile System\nRoll: {np.degrees(roll):.1f}° Pitch: {np.degrees(pitch):.1f}° Yaw: {np.degrees(yaw):.1f}°', 
                 fontweight='bold', fontsize=12)
    
    # Add info text
    info_text = f'Accel: X:{current_data["accel_x"]:.2f} Y:{current_data["accel_y"]:.2f} Z:{current_data["accel_z"]:.2f} m/s²\n'
    info_text += f'Gyro: X:{current_data["gyro_x"]:.2f} Y:{current_data["gyro_y"]:.2f} Z:{current_data["gyro_z"]:.2f} rad/s\n'
    info_text += f'Temp: {current_data["temp"]:.1f}°C'
    ax.text2D(0.02, 0.98, info_text, transform=ax.transAxes, fontsize=9,
              verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))

def update(frame):
    """Animation update function"""
    global current_data
    
    # Read serial data
    if ser.in_waiting > 0:
        try:
            line = ser.readline().decode('utf-8', errors='ignore').strip()
            data = parse_data(line)
            
            if data:
                current_data['accel_x'] = data['accel'][0]
                current_data['accel_y'] = data['accel'][1]
                current_data['accel_z'] = data['accel'][2]
                current_data['gyro_x'] = data['gyro'][0]
                current_data['gyro_y'] = data['gyro'][1]
                current_data['gyro_z'] = data['gyro'][2]
                current_data['temp'] = data['temp']
                
                # Calculate orientation from accelerometer (simplified)
                current_data['roll'] += data['gyro'][0] * 0.05
                current_data['pitch'] += data['gyro'][1] * 0.05
                current_data['yaw'] += data['gyro'][2] * 0.05
        except:
            pass
    
    # Calculate fin deflections based on gyro data (control simulation)
    fin_deflections = [
        current_data['gyro_x'] * 10,  # Front fin
        current_data['gyro_y'] * 10,  # Right fin
        -current_data['gyro_x'] * 10, # Back fin
        -current_data['gyro_y'] * 10  # Left fin
    ]
    
    # Limit fin deflection to realistic angles
    fin_deflections = [max(-30, min(30, d)) for d in fin_deflections]
    
    # Draw missile
    draw_missile(ax, current_data['roll'], current_data['pitch'], current_data['yaw'], fin_deflections)

# Create figure
fig = plt.figure(figsize=(12, 10))
ax = fig.add_subplot(111, projection='3d')

# Set viewing angle
ax.view_init(elev=20, azim=45)

print("\n=== Missile Simulation Started ===")
print("- Tilt sensor to see missile orientation change")
print("- Rotate sensor to see fins deflect")
print("- Close window to exit\n")

# Start animation
ani = FuncAnimation(fig, update, interval=50, cache_frame_data=False)

try:
    plt.show()
except KeyboardInterrupt:
    print("\nSimulation stopped")
finally:
    ser.close()
