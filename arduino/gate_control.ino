#include <Servo.h>

Servo gateServo;

const int SERVO_PIN = 9;
const int CLOSED_ANGLE = 0;
const int OPEN_ANGLE = 90;

void setup() {
  Serial.begin(9600);
  gateServo.attach(SERVO_PIN);
  gateServo.write(CLOSED_ANGLE);
}

void loop() {
  if (Serial.available() > 0) {
    char command = Serial.read();

    if (command == '1') {
      gateServo.write(OPEN_ANGLE);
      delay(4000); // Keep the model gate open briefly.
      gateServo.write(CLOSED_ANGLE);
    } else if (command == '0') {
      gateServo.write(CLOSED_ANGLE);
    }
  }
}
