#include <Arduino.h>
#include <Wire.h>
#include <Adafruit_MPU6050.h>
#include <Adafruit_Sensor.h>

// Built-in LED pin (GPIO 2 for most ESP32 boards)
#define LED_PIN 2

Adafruit_MPU6050 mpu;

void setup()
{
  Serial.begin(115200);
  Serial.println("MPU6050 Guided System - Starting...");

  // Initialize LED pin as output
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, LOW);

  // Initialize I2C communication
  Wire.begin();

  // Initialize MPU6050
  Serial.println("Initializing MPU6050...");
  if (!mpu.begin())
  {
    Serial.println("Failed to find MPU6050 chip!");
    // Fast blink to indicate error
    while (1)
    {
      digitalWrite(LED_PIN, !digitalRead(LED_PIN));
      delay(200);
    }
  }
  Serial.println("MPU6050 Found!");

  // Configure MPU6050 settings
  mpu.setAccelerometerRange(MPU6050_RANGE_8_G);
  Serial.print("Accelerometer range: ");
  switch (mpu.getAccelerometerRange())
  {
  case MPU6050_RANGE_2_G:
    Serial.println("+-2G");
    break;
  case MPU6050_RANGE_4_G:
    Serial.println("+-4G");
    break;
  case MPU6050_RANGE_8_G:
    Serial.println("+-8G");
    break;
  case MPU6050_RANGE_16_G:
    Serial.println("+-16G");
    break;
  }

  mpu.setGyroRange(MPU6050_RANGE_500_DEG);
  Serial.print("Gyro range: ");
  switch (mpu.getGyroRange())
  {
  case MPU6050_RANGE_250_DEG:
    Serial.println("+- 250 deg/s");
    break;
  case MPU6050_RANGE_500_DEG:
    Serial.println("+- 500 deg/s");
    break;
  case MPU6050_RANGE_1000_DEG:
    Serial.println("+- 1000 deg/s");
    break;
  case MPU6050_RANGE_2000_DEG:
    Serial.println("+- 2000 deg/s");
    break;
  }

  mpu.setFilterBandwidth(MPU6050_BAND_21_HZ);
  Serial.print("Filter bandwidth: ");
  switch (mpu.getFilterBandwidth())
  {
  case MPU6050_BAND_260_HZ:
    Serial.println("260 Hz");
    break;
  case MPU6050_BAND_184_HZ:
    Serial.println("184 Hz");
    break;
  case MPU6050_BAND_94_HZ:
    Serial.println("94 Hz");
    break;
  case MPU6050_BAND_44_HZ:
    Serial.println("44 Hz");
    break;
  case MPU6050_BAND_21_HZ:
    Serial.println("21 Hz");
    break;
  case MPU6050_BAND_10_HZ:
    Serial.println("10 Hz");
    break;
  case MPU6050_BAND_5_HZ:
    Serial.println("5 Hz");
    break;
  }

  Serial.println("\n=== System Ready ===\n");

  // Blink LED 3 times to indicate successful initialization
  for (int i = 0; i < 3; i++)
  {
    digitalWrite(LED_PIN, HIGH);
    delay(200);
    digitalWrite(LED_PIN, LOW);
    delay(200);
  }

  delay(500);
}

void loop()
{
  // Blink LED to show system is running
  digitalWrite(LED_PIN, HIGH);

  // Get new sensor events
  sensors_event_t accel, gyro, temp;
  mpu.getEvent(&accel, &gyro, &temp);

  // Display acceleration data (m/s^2)
  Serial.print("Accel X:");
  Serial.print(accel.acceleration.x, 2);
  Serial.print(" Y:");
  Serial.print(accel.acceleration.y, 2);
  Serial.print(" Z:");
  Serial.print(accel.acceleration.z, 2);
  Serial.print(" m/s² | ");

  // Display gyroscope data (rad/s)
  Serial.print("Gyro X:");
  Serial.print(gyro.gyro.x, 2);
  Serial.print(" Y:");
  Serial.print(gyro.gyro.y, 2);
  Serial.print(" Z:");
  Serial.print(gyro.gyro.z, 2);
  Serial.print(" rad/s | ");

  // Display temperature
  Serial.print("Temp:");
  Serial.print(temp.temperature, 1);
  Serial.println("°C");

  digitalWrite(LED_PIN, LOW);
  delay(100); // Update every 100ms for smoother data
}