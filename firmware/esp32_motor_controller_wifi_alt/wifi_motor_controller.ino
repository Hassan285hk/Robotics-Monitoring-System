
#include <WiFi.h>
#include <WebServer.h>

// =====================================
// WIFI SETTINGS
// =====================================

const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";

WebServer server(80);

// =====================================
// L298N MOTOR PINS
// =====================================

// Steering Motor - Channel A
#define ENA 25
#define IN1 26
#define IN2 27

// Drive Motors - Channel B
#define IN3 18
#define IN4 19
#define ENB 23

// =====================================
// SPEED SETTINGS
// =====================================

int driveSpeed = 255;
int steeringSpeed = 200;

char currentCommand = 'S';

unsigned long lastCommandTime = 0;
const unsigned long safetyTimeout = 700;

// =====================================
// DRIVE MOTOR
// =====================================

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

// =====================================
// STEERING MOTOR
// =====================================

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

// =====================================
// STOP ALL MOTORS
// =====================================

void stopAll() {
  driveStop();
  steerStop();
}

// =====================================
// MOVEMENT COMMANDS
// =====================================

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

    case 'I':
      driveForward();
      steerRight();
      break;

    case 'G':
      driveForward();
      steerLeft();
      break;

    case 'H':
      driveBackward();
      steerLeft();
      break;

    case 'J':
      driveBackward();
      steerRight();
      break;

    case 'S':
      stopAll();
      break;

    default:
      break;
  }
}

// =====================================
// WEB DASHBOARD
// =====================================

const char dashboard[] PROGMEM = R"rawliteral(

<!DOCTYPE html>
<html>

<head>

<meta name="viewport"
content="width=device-width, initial-scale=1">

<title>Smart RC Car Dashboard</title>

<style>

* {
  box-sizing: border-box;
}

body {
  margin: 0;
  padding: 20px;
  background: #0b1120;
  color: white;
  font-family: Arial, sans-serif;
  text-align: center;
}

.container {
  max-width: 850px;
  margin: auto;
}

h1 {
  color: #38bdf8;
}

.panel {
  background: #172033;
  padding: 20px;
  border-radius: 16px;
  margin: 20px 0;
}

img {
  width: 100%;
  max-width: 640px;
  aspect-ratio: 16 / 9;
  object-fit: contain;
  background: black;
  border-radius: 12px;
}

input {
  padding: 12px;
  width: 65%;
  max-width: 300px;
  border-radius: 8px;
  border: none;
}

button {
  padding: 16px;
  margin: 5px;
  min-width: 75px;
  border: none;
  border-radius: 12px;
  background: #334155;
  color: white;
  font-size: 20px;
  font-weight: bold;
  cursor: pointer;
  touch-action: none;
  user-select: none;
}

button:active {
  background: #0284c7;
}

.stop {
  background: #dc2626;
}

.grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  max-width: 330px;
  margin: auto;
}

.speed button {
  font-size: 15px;
}

#status {
  color: #4ade80;
}

</style>

</head>

<body>

<div class="container">

<h1>SMART RC CAR</h1>

<p>Wi-Fi Controlled Car Dashboard</p>

<!-- CAMERA -->

<div class="panel">

<h2>LIVE CAMERA</h2>

<img id="camera"
alt="Camera stream">

<br><br>

<input
id="cameraIP"
placeholder="ESP32-CAM IP Address">

<button onclick="connectCamera()">
Connect Camera
</button>

<p id="cameraStatus">
Camera not connected
</p>

</div>

<!-- MOVEMENT -->

<div class="panel">

<h2>CAR MOVEMENT</h2>

<div class="grid">

<div></div>

<button data-cmd="F">â–²</button>

<div></div>

<button data-cmd="L">â—€</button>

<button class="stop" data-cmd="S">
STOP
</button>

<button data-cmd="R">â–¶</button>

<div></div>

<button data-cmd="B">â–¼</button>

<div></div>

</div>

<h3>Diagonal Movement</h3>

<button data-cmd="G">â†–</button>
<button data-cmd="I">â†—</button>
<button data-cmd="H">â†™</button>
<button data-cmd="J">â†˜</button>

<p id="status">CAR READY</p>

</div>

<!-- SPEED -->

<div class="panel speed">

<h2>SPEED CONTROL</h2>

<button onclick="setSpeed(100)">
LOW
</button>

<button onclick="setSpeed(180)">
MEDIUM
</button>

<button onclick="setSpeed(255)">
HIGH
</button>

</div>

</div>

<script>

// =====================================
// MOVEMENT CONTROL
// =====================================

let activeCommand = 'S';
let holdTimer = null;

function sendCommand(cmd) {

  fetch('/cmd?c=' + cmd)
    .catch(() => {});

  document.getElementById('status').innerText =
    cmd === 'S' ? 'STOPPED' : 'MOVING: ' + cmd;

}

function startMove(cmd) {

  if (holdTimer) {
    clearInterval(holdTimer);
  }

  activeCommand = cmd;

  sendCommand(cmd);

  holdTimer = setInterval(() => {
    sendCommand(activeCommand);
  }, 250);

}

function stopCar() {

  if (holdTimer) {
    clearInterval(holdTimer);
  }

  holdTimer = null;
  activeCommand = 'S';

  sendCommand('S');

}

// =====================================
// BUTTON EVENTS
// =====================================

document.querySelectorAll('[data-cmd]')
.forEach(button => {

  const cmd = button.dataset.cmd;

  if (cmd === 'S') {

    button.addEventListener('click', stopCar);
    return;

  }

  button.addEventListener('pointerdown', e => {

    e.preventDefault();
    startMove(cmd);

  });

  button.addEventListener('pointerup', stopCar);

  button.addEventListener('pointercancel', stopCar);

  button.addEventListener('pointerleave', stopCar);

});

// =====================================
// SAFETY
// =====================================

document.addEventListener('visibilitychange', () => {

  if (document.hidden) {
    stopCar();
  }

});

window.addEventListener('blur', stopCar);

// =====================================
// SPEED CONTROL
// =====================================

function setSpeed(speed) {

  fetch('/speed?v=' + speed)
    .catch(() => {});

  document.getElementById('status').innerText =
    'SPEED: ' + speed;

}

// =====================================
// CAMERA CONNECTION
// =====================================

function connectCamera() {

  let ip = document
    .getElementById('cameraIP')
    .value.trim();

  if (!ip) {
    alert('Enter ESP32-CAM IP address');
    return;
  }

  document.getElementById('camera').src =
    'http://' + ip + ':81/stream';

  document.getElementById('cameraStatus').innerText =
    'Connecting...';

}

document.getElementById('camera').onload = () => {

  document.getElementById('cameraStatus').innerText =
    'Camera Connected';

};

document.getElementById('camera').onerror = () => {

  document.getElementById('cameraStatus').innerText =
    'Camera connection failed';

};

</script>

</body>
</html>

)rawliteral";

// =====================================
// COMMAND HANDLER
// =====================================

void handleCommand() {

  if (!server.hasArg("c")) {
    server.send(400, "text/plain", "Missing command");
    return;
  }

  String value = server.arg("c");

  if (value.length() != 1) {
    server.send(400, "text/plain", "Invalid command");
    return;
  }

  char cmd = value.charAt(0);

  if (String("FBLRIGHJS").indexOf(cmd) == -1) {
    server.send(400, "text/plain", "Invalid command");
    return;
  }

  executeCommand(cmd);

  lastCommandTime = millis();

  server.send(200, "text/plain", "OK");

}

// =====================================
// SPEED HANDLER
// =====================================

void handleSpeed() {

  if (!server.hasArg("v")) {
    server.send(400, "text/plain", "Missing speed");
    return;
  }

  int speed = server.arg("v").toInt();

  if (speed != 100 &&
      speed != 180 &&
      speed != 255) {

    server.send(400, "text/plain", "Invalid speed");
    return;
  }

  driveSpeed = speed;

  if (currentCommand == 'F' ||
      currentCommand == 'B' ||
      currentCommand == 'I' ||
      currentCommand == 'G' ||
      currentCommand == 'H' ||
      currentCommand == 'J') {

    executeCommand(currentCommand);

  }

  server.send(200, "text/plain", "Speed updated");

}

// =====================================
// SETUP
// =====================================

void setup() {

  Serial.begin(115200);

  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);

  pinMode(IN3, OUTPUT);
  pinMode(IN4, OUTPUT);

  ledcAttach(ENA, 1000, 8);
  ledcAttach(ENB, 1000, 8);

  stopAll();

  WiFi.mode(WIFI_STA);
  WiFi.begin(ssid, password);

  Serial.print("Connecting to WiFi");

  unsigned long startTime = millis();

  while (WiFi.status() != WL_CONNECTED &&
         millis() - startTime < 20000) {

    delay(500);
    Serial.print(".");

  }

  if (WiFi.status() != WL_CONNECTED) {

    Serial.println("\nWiFi connection failed!");

    stopAll();

    while (true) {
      delay(1000);
    }

  }

  Serial.println("\nWiFi connected!");

  Serial.print("Dashboard IP: ");
  Serial.println(WiFi.localIP());

  server.on("/", []() {

    server.send_P(
      200,
      "text/html",
      dashboard
    );

  });

  server.on("/cmd", handleCommand);

  server.on("/speed", handleSpeed);

  server.begin();

  lastCommandTime = millis();

  Serial.println("Web Dashboard Ready!");

}

// =====================================
// MAIN LOOP
// =====================================

void loop() {

  server.handleClient();

  // Automatic safety stop

  if (currentCommand != 'S' &&
      millis() - lastCommandTime > safetyTimeout) {

    executeCommand('S');

    Serial.println("Safety Stop Activated!");

  }

}
