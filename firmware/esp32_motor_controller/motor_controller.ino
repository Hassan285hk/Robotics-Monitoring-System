
#include "BluetoothSerial.h"

BluetoothSerial SerialBT;

// L298N pins
// Steering motor - Channel A
#define ENA 25
#define IN1 26
#define IN2 27

// Drive motors - Channel B
#define IN3 18
#define IN4 19
#define ENB 23

// Speed settings
int driveSpeed = 255;
int steeringSpeed = 200;

// Current movement
char currentCommand = 'S';

// -------------------------
// DRIVE MOTOR
// -------------------------

void driveForward() {
  digitalWrite(IN3, HIGH);
  digitalWrite(IN4, LOW);
  ledcWrite(ENB, driveSpeed);
}

void driveBackward() {
  digitalWrite(IN3, LOW);
  digitalWrite(IN4, HIGH);
  ledcWrite(ENB, driveSpeed);
}

void driveStop() {
  digitalWrite(IN3, LOW);
  digitalWrite(IN4, LOW);
  ledcWrite(ENB, 0);
}

// -------------------------
// STEERING MOTOR
// -------------------------

void steerLeft() {
  digitalWrite(IN1, HIGH);
  digitalWrite(IN2, LOW);
  ledcWrite(ENA, steeringSpeed);
}

void steerRight() {
  digitalWrite(IN1, LOW);
  digitalWrite(IN2, HIGH);
  ledcWrite(ENA, steeringSpeed);
}

void steerStop() {
  digitalWrite(IN1, LOW);
  digitalWrite(IN2, LOW);
  ledcWrite(ENA, 0);
}

// -------------------------
// STOP ALL
// -------------------------

void stopAll() {
  driveStop();
  steerStop();
}

// -------------------------
// MOVEMENT CONTROL
// -------------------------

void executeCommand(char cmd) {

  currentCommand = cmd;

  switch (cmd) {

    case 'F':
      driveForward();
      steerStop();
      break;

    case 'B':
      driveBackward();
      steerStop();
      break;

    case 'L':
      driveStop();
      steerLeft();
      break;

    case 'R':
      driveStop();
      steerRight();
      break;

    // Forward + Right
    case 'I':
      driveForward();
      steerRight();
      break;

    // Forward + Left
    case 'G':
      driveForward();
      steerLeft();
      break;

    // Backward + Left
    case 'H':
      driveBackward();
      steerLeft();
      break;

    // Backward + Right
    case 'J':
      driveBackward();
      steerRight();
      break;

    case 'S':
      stopAll();
      break;
  }
}

// -------------------------
// SETUP
// -------------------------

void setup() {

  Serial.begin(115200);

  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);
  pinMode(IN3, OUTPUT);
  pinMode(IN4, OUTPUT);

  ledcAttach(ENA, 1000, 8);
  ledcAttach(ENB, 1000, 8);

  stopAll();

  if (!SerialBT.begin("RC_CAR")) {
    Serial.println("Bluetooth Failed!");
    while (true) {
      delay(1000);
    }
  }

  Serial.println("RC CAR READY");
  Serial.println("Bluetooth: RC_CAR");
}

// -------------------------
// MAIN LOOP
// -------------------------

void loop() {

  while (SerialBT.available()) {

    char cmd = SerialBT.read();

    if (cmd == '\n' || cmd == '\r' || cmd == ' ') {
      continue;
    }

    Serial.print("Received: ");
    Serial.println(cmd);

    // Speed control
    if (cmd == '9') {
      driveSpeed = 255;
      Serial.println("HIGH SPEED");
      executeCommand(currentCommand);
    }

    else if (cmd == '3') {
      driveSpeed = 180;
      Serial.println("MEDIUM SPEED");
      executeCommand(currentCommand);
    }

    else if (cmd == '1') {
      driveSpeed = 100;
      Serial.println("LOW SPEED");
      executeCommand(currentCommand);
    }

    // Movement control
    else {
      executeCommand(cmd);
    }
  }
}
