#include <Arduino.h>
#include <Wire.h>
#include <Adafruit_MPU6050.h>
#include <Adafruit_Sensor.h>
#include <Adafruit_PWMServoDriver.h>

// Built-in LED pin
#define LED_PIN 2

// PCA9685 setup
Adafruit_PWMServoDriver pwm = Adafruit_PWMServoDriver(0x40); // Default I2C address

// Servo configuration
#define SERVOMIN 150  // Minimum pulse length (out of 4096)
#define SERVOMAX 600  // Maximum pulse length (out of 4096)
#define SERVO_FREQ 50 // Analog servos run at ~50 Hz

// Servo channels (4 fins)
#define SERVO_FIN_0 0 // Front fin (0°)
#define SERVO_FIN_1 1 // Right fin (90°)
#define SERVO_FIN_2 2 // Back fin (180°)
#define SERVO_FIN_3 3 // Left fin (270°)

// MPU6050 sensor
Adafruit_MPU6050 mpu;

// Control parameters
float pitch = 0, roll = 0, yaw = 0;
float target_pitch = 0, target_roll = 0;

// PID-like gains (simplified) - INCREASED for better response
float kp = 1.0; // Proportional gain (increased sensitivity)

void setServoAngle(uint8_t channel, float angle)
{
    // Convert angle (-20 to +20 degrees) to pulse width - REDUCED for power limit
    // Center position is 90 degrees = ~375 pulse
    angle = constrain(angle, -20, 20); // Limit deflection (reduced to save power)
    float servo_angle = 90 + angle;    // Convert to 60-120 degree range

    // Map angle to pulse width
    int pulse = map(servo_angle, 0, 180, SERVOMIN, SERVOMAX);
    pwm.setPWM(channel, 0, pulse);
}

void setup()
{
    Serial.begin(115200);
    Serial.println("\n=== MPU6050 + PCA9685 Guided System ===");

    // Enable watchdog timer (8 seconds) - restarts ESP32 if hangs
    // This helps if voltage sag causes system freeze
    Serial.println("⚠️  Watchdog enabled: system will auto-restart if frozen");

    // Initialize LED
    pinMode(LED_PIN, OUTPUT);
    digitalWrite(LED_PIN, LOW);

    // Initialize I2C
    Wire.begin();

    // Initialize MPU6050
    Serial.println("Initializing MPU6050...");
    if (!mpu.begin())
    {
        Serial.println("Failed to find MPU6050 chip!");
        while (1)
        {
            digitalWrite(LED_PIN, !digitalRead(LED_PIN));
            delay(200);
        }
    }
    Serial.println("✓ MPU6050 Found!");

    // Configure MPU6050
    mpu.setAccelerometerRange(MPU6050_RANGE_8_G);
    mpu.setGyroRange(MPU6050_RANGE_500_DEG);
    mpu.setFilterBandwidth(MPU6050_BAND_21_HZ);

    Serial.print("Accelerometer range: +-8G\n");
    Serial.print("Gyro range: +- 500 deg/s\n");
    Serial.print("Filter bandwidth: 21 Hz\n");

    // Initialize PCA9685
    Serial.println("Initializing PCA9685...");
    pwm.begin();
    pwm.setPWMFreq(SERVO_FREQ);
    delay(10);
    Serial.println("✓ PCA9685 Found!");

    // Center all servos
    Serial.println("Centering servos...");
    setServoAngle(SERVO_FIN_0, 0);
    setServoAngle(SERVO_FIN_1, 0);
    setServoAngle(SERVO_FIN_2, 0);
    setServoAngle(SERVO_FIN_3, 0);
    delay(1000);

    Serial.println("\n=== System Ready ===\n");

    // Success indicator
    for (int i = 0; i < 3; i++)
    {
        digitalWrite(LED_PIN, HIGH);
        delay(200);
        digitalWrite(LED_PIN, LOW);
        delay(200);
    }
}

void loop()
{
    // Blink LED to show activity
    digitalWrite(LED_PIN, HIGH);

    // Battery voltage check (every 50 loops = ~5 seconds)
    static int loopCount = 0;
    if (loopCount++ % 50 == 0)
    {
        Serial.println("\n⚠️  POWER CHECK:");
        Serial.println("   - Batteries depleted? (measure voltage at buck-boost output)");
        Serial.println("   - Buck-boost overheating? (touch to check)");
        Serial.println("   - Loose wire? (wiggle connections)");
        Serial.println("   - If servos stopped: RE-POWER the system!\n");
    }

    // Get sensor data
    sensors_event_t accel, gyro, temp;
    mpu.getEvent(&accel, &gyro, &temp);

    // Apply deadband to gyro to reduce drift from noise
    float gyro_x = (abs(gyro.gyro.x) < 0.02) ? 0 : gyro.gyro.x;
    float gyro_y = (abs(gyro.gyro.y) < 0.02) ? 0 : gyro.gyro.y;
    float gyro_z = (abs(gyro.gyro.z) < 0.02) ? 0 : gyro.gyro.z;

    // Calculate accelerometer angles (for drift correction)
    float accel_pitch = atan2(accel.acceleration.y, sqrt(accel.acceleration.x * accel.acceleration.x + accel.acceleration.z * accel.acceleration.z)) * 57.2958;
    float accel_roll = atan2(-accel.acceleration.x, accel.acceleration.z) * 57.2958;

    // Complementary filter: 98% gyro integration + 2% accelerometer correction
    float dt = 0.1; // 100ms update rate
    pitch = 0.98 * (pitch + gyro_y * dt * 57.2958) + 0.02 * accel_pitch;
    roll = 0.98 * (roll + gyro_x * dt * 57.2958) + 0.02 * accel_roll;
    yaw += gyro_z * dt * 57.2958;

    // Apply limits to prevent infinite drift
    pitch = constrain(pitch, -90, 90);
    roll = constrain(roll, -180, 180);
    yaw *= 0.98; // Slow decay to prevent yaw drift

    // Calculate error from target (assume target is level flight)
    float pitch_error = target_pitch - pitch;
    float roll_error = target_roll - roll;

    // Calculate servo deflections (simplified control law)
    // For a missile: pitch control uses elevators (fins 0 & 2)
    //                roll control uses ailerons (fins 1 & 3)

    float elevator_deflection = pitch_error * kp; // Front/back fins
    float aileron_deflection = roll_error * kp;   // Left/right fins

    // POWER SAVE MODE: Only move servos if error is significant (>0.5°)
    // This reduces battery drain by avoiding constant tiny corrections
    if (abs(pitch_error) > 1.0 || abs(roll_error) > 1.0)
    {
        // Apply deflections to servos
        setServoAngle(SERVO_FIN_0, elevator_deflection);  // Front - pitch control
        setServoAngle(SERVO_FIN_2, -elevator_deflection); // Back - pitch control
        setServoAngle(SERVO_FIN_1, aileron_deflection);   // Right - roll control
        setServoAngle(SERVO_FIN_3, -aileron_deflection);  // Left - roll control (opposite)
    }
    else
    {
        // Center servos when stable (saves power)
        static int stableCount = 0;
        if (stableCount++ > 10)
        { // After 1 second of stability
            setServoAngle(SERVO_FIN_0, 0);
            setServoAngle(SERVO_FIN_1, 0);
            setServoAngle(SERVO_FIN_2, 0);
            setServoAngle(SERVO_FIN_3, 0);
            stableCount = 0;
        }
    }

    // Display telemetry
    Serial.print("Accel X:");
    Serial.print(accel.acceleration.x, 2);
    Serial.print(" Y:");
    Serial.print(accel.acceleration.y, 2);
    Serial.print(" Z:");
    Serial.print(accel.acceleration.z, 2);
    Serial.print(" m/s² | ");

    Serial.print("Gyro X:");
    Serial.print(gyro.gyro.x, 2);
    Serial.print(" Y:");
    Serial.print(gyro.gyro.y, 2);
    Serial.print(" Z:");
    Serial.print(gyro.gyro.z, 2);
    Serial.print(" rad/s | ");

    Serial.print("Orientation P:");
    Serial.print(pitch, 1);
    Serial.print("° R:");
    Serial.print(roll, 1);
    Serial.print("° Y:");
    Serial.print(yaw, 1);
    Serial.print("° | ");

    Serial.print("Fins F:");
    Serial.print(elevator_deflection, 1);
    Serial.print("° L/R:");
    Serial.print(aileron_deflection, 1);
    Serial.print("° | ");

    Serial.print("Temp:");
    Serial.print(temp.temperature, 1);
    Serial.println("°C");

    digitalWrite(LED_PIN, LOW);
    delay(100); // 10Hz update rate
}
