#include <Arduino.h>
#include <Wire.h>
#include <Adafruit_PWMServoDriver.h>

Adafruit_PWMServoDriver pwm = Adafruit_PWMServoDriver(0x40);

#define SERVOMIN 150
#define SERVOMAX 600
#define SERVO_FREQ 50

void setServoAngle(uint8_t channel, float angle)
{
    angle = constrain(angle, -30, 30);
    float servo_angle = 90 + angle;
    int pulse = map(servo_angle, 0, 180, SERVOMIN, SERVOMAX);
    pwm.setPWM(channel, 0, pulse);
}

void setup()
{
    Serial.begin(115200);
    Serial.println("\n=== Servo Test ===");

    Wire.begin();
    pwm.begin();
    pwm.setPWMFreq(SERVO_FREQ);
    delay(10);

    Serial.println("Testing each servo individually...");
}

void loop()
{
    // Test each servo one by one
    Serial.println("\nTesting Servo 0 (Front)");
    setServoAngle(0, -20);
    delay(1000);
    setServoAngle(0, 0);
    delay(1000);
    setServoAngle(0, 20);
    delay(1000);
    setServoAngle(0, 0);
    delay(1000);

    Serial.println("Testing Servo 1 (Right)");
    setServoAngle(1, -20);
    delay(1000);
    setServoAngle(1, 0);
    delay(1000);
    setServoAngle(1, 20);
    delay(1000);
    setServoAngle(1, 0);
    delay(1000);

    Serial.println("Testing Servo 2 (Back) <-- CHECK THIS ONE");
    setServoAngle(2, -20);
    delay(1000);
    setServoAngle(2, 0);
    delay(1000);
    setServoAngle(2, 20);
    delay(1000);
    setServoAngle(2, 0);
    delay(1000);

    Serial.println("Testing Servo 3 (Left)");
    setServoAngle(3, -20);
    delay(1000);
    setServoAngle(3, 0);
    delay(1000);
    setServoAngle(3, 20);
    delay(1000);
    setServoAngle(3, 0);
    delay(1000);

    Serial.println("\n=== Test complete, repeating... ===\n");
    delay(2000);
}
