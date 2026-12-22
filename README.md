# Robotics Monitoring System

![Platform](https://img.shields.io/badge/Platform-ESP32--WROOM%20%7C%20ESP32--CAM-FF6A00?style=flat-square)
![Sensor](https://img.shields.io/badge/Camera-OV2640%20QQVGA-1F1F1F?style=flat-square)
![Control](https://img.shields.io/badge/Control-Bluetooth%20Classic%20(RC__CAR)-FF8C38?style=flat-square)
![Streaming](https://img.shields.io/badge/Video-Wi--Fi%20MJPEG%20(%3A81%2Fstream)-1F1F1F?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-444444?style=flat-square)

An ESP32-based **remote-controlled agricultural safety and field-monitoring robot** combining **Bluetooth motor control** with **live wireless MJPEG camera streaming**. Built with two independent ESP32 boards so operators can visually inspect crops, uneven ground, and hard-to-reach areas from a browser before stepping into the field.

![RC DRIVE Dashboard with Live ESP32-CAM Stream](assets/dashboard_screenshots/rc_drive_live_stream.png)

> **Honest Scope Note:** This prototype provides remote visual inspection to assist human judgment. It does **not** perform automatic AI threat detection, obstacle avoidance, or autonomous navigation.

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Problem Statement](#2-problem-statement)
3. [Project Objectives](#3-project-objectives)
4. [Key Features](#4-key-features)
5. [Hardware Components](#5-hardware-components)
6. [Software & Technologies](#6-software--technologies)
7. [System Architecture](#7-system-architecture)
8. [Hardware Connections & Circuit Diagrams](#8-hardware-connections--circuit-diagrams)
9. [GPIO Pin Configuration](#9-gpio-pin-configuration)
10. [Repository Structure](#10-repository-structure)
11. [Installation Requirements](#11-installation-requirements)
12. [Arduino IDE Setup](#12-arduino-ide-setup)
13. [Upload — ESP32-WROOM Motor Controller](#13-upload--esp32-wroom-motor-controller)
14. [Upload — AI Thinker ESP32-CAM](#14-upload--ai-thinker-esp32-cam)
15. [Camera Dashboard Access](#15-camera-dashboard-access)
16. [Bluetooth Control Instructions](#16-bluetooth-control-instructions)
17. [Working Principle](#17-working-principle)
18. [Troubleshooting](#18-troubleshooting)
19. [Unverified Items Pending Hardware Check](#19-unverified-items-pending-hardware-check)
20. [Future Improvements](#20-future-improvements)
21. [Contributors & License](#21-contributors--license)

---

## 1. Project Overview

The **Robotics Monitoring System** (Agricultural Safety & Smart Field Scout Robot) is a dual-microcontroller robotics prototype designed around two dedicated wireless paths:

- **Motor Control Subsystem:** An **ESP32-WROOM** receives single-character movement and speed commands over **Bluetooth Classic (`RC_CAR`)** and drives an **L298N** dual H-bridge controlling steering and propulsion DC motors.
- **Video Monitoring Subsystem:** An **AI Thinker ESP32-CAM (OV2640)** connects to a local Wi-Fi network in STA mode, hosts an embedded monitoring webpage on **port `80`**, and streams live QQVGA (`160 × 120`) MJPEG frames on **port `81` (`/stream`)**.

A separate local web interface (**RC DRIVE**, in `dashboard/`) is also included for viewing the live stream with dynamic IP configuration, auto-reconnect, fullscreen mode, and a future-ready HTTP drive panel (**Preview Mode** while the primary motor firmware uses Bluetooth).

---

## 2. Problem Statement

Inspecting agricultural fields manually exposes farmers and workers to practical risks:

- **Dangerous wildlife:** Snakes and other animals can be concealed in dense crops.
- **Hidden ground hazards:** Uneven terrain, debris, or obstacles are difficult to spot from a distance.
- **Limited access:** Remote or cramped areas are tedious and risky to enter blindly.

---

## 3. Project Objectives

1. Drive a remote-controlled robotic platform reliably using Bluetooth serial commands.
2. Stream live wireless video over Wi-Fi from a low-cost ESP32-CAM module.
3. Provide a clean, responsive browser dashboard with live preview, reconnect, and fullscreen controls.
4. Keep motor control and camera streaming on independent hardware and communication paths for simplicity and fault isolation.
5. Document exact verified wiring, firmware behavior, and unverified power details honestly.

---

## 4. Key Features

- **Confirmed Working:**
  - Bluetooth Classic (`RC_CAR`) 8-way directional control (`F, B, L, R, I, G, H, J`) plus `S` (stop).
  - Three selectable drive speeds via PWM (`1` = `100`, `3` = `180`, `9` = `255`) at `1000 Hz`, 8-bit resolution.
  - AI Thinker ESP32-CAM with OV2640 initialized with **PSRAM** and **double frame buffering (`CAMERA_GRAB_LATEST`)**.
  - Embedded dark-theme monitoring webpage served directly by the ESP32-CAM at `http://<ESP32_IP>/` (port `80`).
  - Live MJPEG video stream at `http://<ESP32_IP>:81/stream` (port `81`, QQVGA `160 × 120`, JPEG quality `25`).
  - Verified live streaming in the **RC DRIVE** dashboard (`dashboard/`) with configurable IP, reconnect, auto-retry backoff, and fullscreen.
- **Prepared / Future-Ready (Not Yet Paired):**
  - Alternate Wi-Fi HTTP motor controller sketch (`firmware/esp32_motor_controller_wifi_alt/wifi_motor_controller.ino`) with `700 ms` safety auto-stop timeout.
  - RC DRIVE drive pad operates honestly in **Preview Mode** until paired with an HTTP motor controller.

---

## 5. Hardware Components

| Component | Role | Status |
|---|---|---|
| **ESP32-WROOM** dev board | Main motor controller (`RC_CAR` Bluetooth + PWM) | Confirmed |
| **AI Thinker ESP32-CAM** | Dedicated Wi-Fi camera streaming board | Confirmed (USB programmer power) |
| **OV2640 Camera Sensor** | Live image capture (`160 × 120` JPEG) | Confirmed |
| **L298N Motor Driver** | Dual H-bridge (Ch A steering, Ch B drive) | Signal map confirmed |
| **DC Motors** | Steering motor (Ch A) + Drive motors (Ch B) | Channel map confirmed; ratings TBD |
| **ESP32-CAM USB Programmer** | Flashing & verified camera test power | Confirmed |
| **Buck Converter** | Planned regulated `5 V` field supply | **UNVERIFIED / TO BE TESTED** |
| **Battery / Power Supply** | Mobile power source | **Specs TBD / TO BE TESTED** |

Full details: [`hardware/components.md`](hardware/components.md).

---

## 6. Software & Technologies

- **IDE & Language:** Arduino IDE, Embedded C++ (`ESP32` board core v3.x `ledcAttach` API)
- **ESP32 Libraries:** `BluetoothSerial.h`, `WiFi.h`, `esp_camera.h`, `esp_http_server.h`, `WebServer.h` (alt sketch)
- **Frontend:** Vanilla HTML5, CSS3, ES Modules JavaScript (zero frameworks, zero build step)
- **Protocols:** Bluetooth Classic SPP (motor control), HTTP/1.1 & `multipart/x-mixed-replace` MJPEG (camera video)

---

## 7. System Architecture

![Figure 4 — System Communication Architecture](hardware/diagrams/system_communication_architecture.png)

Motor control and camera monitoring are **completely independent**:

```text
PATH 1 — MOTOR CONTROL (Bluetooth)      PATH 2 — CAMERA MONITORING (Wi-Fi)
Bluetooth Controller (Phone/App)        AI Thinker ESP32-CAM + OV2640
        │                                       │
        ▼  Bluetooth SPP ("RC_CAR")             ▼  Wi-Fi STA (e.g., 50.0.0.40)
   ESP32-WROOM                          Live MJPEG Stream (:81/stream)
        │                                       │
        ▼  6× GPIO + PWM (1000 Hz)              ▼  HTTP / Browser
 L298N Motor Driver                     Monitoring Dashboard (Port 80 / RC DRIVE)
        │
        ▼
DC Motors (Steering + Drive)
```

Editable source: [`hardware/diagrams/system_communication_architecture.svg`](hardware/diagrams/system_communication_architecture.svg) · Detailed notes: [`documentation/system_architecture.md`](documentation/system_architecture.md).

---

## 8. Hardware Connections & Circuit Diagrams

Engineering diagrams (A4 landscape, 300 DPI PNG + editable SVG) with pin-to-pin wiring tables: [`hardware/diagrams/README.md`](hardware/diagrams/README.md). Dashed lines mark **UNVERIFIED** connections.

### Figure 1 — ESP32-WROOM Motor Controller Circuit
![Figure 1 — ESP32-WROOM Motor Controller Circuit](hardware/diagrams/motor_controller_circuit.png)
[SVG](hardware/diagrams/motor_controller_circuit.svg)

### Figure 2 — AI Thinker ESP32-CAM Circuit (Buck Path Marked UNVERIFIED)
![Figure 2 — AI Thinker ESP32-CAM Circuit](hardware/diagrams/esp32_camera_circuit.png)
[SVG](hardware/diagrams/esp32_camera_circuit.svg)

### Figure 3 — Complete Hardware Wiring Diagram
![Figure 3 — Complete Hardware Wiring Diagram](hardware/diagrams/complete_hardware_wiring.png)
[SVG](hardware/diagrams/complete_hardware_wiring.svg)

### Figure 4 — System Communication Architecture
See [Section 7](#7-system-architecture) · [SVG](hardware/diagrams/system_communication_architecture.svg)

> **Safety Warning:** Powering the ESP32-CAM from the buck converter is **UNVERIFIED / TO BE TESTED**. Always measure the buck converter output with a multimeter before connecting it to the ESP32-CAM `5V` pin.

---

## 9. GPIO Pin Configuration

### ESP32-WROOM ↔ L298N (Motor Controller)

| ESP32-WROOM | L298N | Function | Channel / Motor |
|---|---|---|---|
| `GPIO 25` | `ENA` | PWM Enable A | Channel A — Steering Motor (`OUT1`/`OUT2`) |
| `GPIO 26` | `IN1` | Direction A1 | Channel A — Steering Motor |
| `GPIO 27` | `IN2` | Direction A2 | Channel A — Steering Motor |
| `GPIO 18` | `IN3` | Direction B1 | Channel B — Drive Motors (`OUT3`/`OUT4`) |
| `GPIO 19` | `IN4` | Direction B2 | Channel B — Drive Motors |
| `GPIO 23` | `ENB` | PWM Enable B | Channel B — Drive Motors |
| `GND` | `GND` | Common Ground | Shared logic reference |

Full pin configuration including all 16 internal **AI Thinker ESP32-CAM ↔ OV2640** camera pins: [`hardware/pin_configuration.md`](hardware/pin_configuration.md).

---

## 10. Repository Structure

```text
ROBOTICS-MONITORING-SYSTEM/
├── README.md
├── LICENSE
├── .gitignore
├── firmware/
│   ├── README.md
│   ├── esp32_motor_controller/
│   │   └── motor_controller.ino          # Primary Bluetooth motor controller (RC_CAR)
│   ├── esp32_motor_controller_wifi_alt/
│   │   └── wifi_motor_controller.ino     # Alternate HTTP motor controller (credentials redacted)
│   └── esp32_camera/
│       └── esp32_camera.ino              # AI Thinker ESP32-CAM + OV2640 (credentials redacted)
├── dashboard/
│   ├── README.md
│   ├── index.html                        # RC DRIVE orange-and-black control dashboard
│   ├── js/                               # config, storage, camera, hardware, controls, ui, app
│   ├── styles/                           # tokens, layout, components
│   └── embedded_camera_page/
│       └── index.html                    # Standalone CDN-free camera dashboard reference
├── hardware/
│   ├── components.md
│   ├── pin_configuration.md
│   ├── diagrams/                         # Current engineering diagrams (300 DPI PNG + SVG)
│   │   ├── README.md                     # Diagram guide + pin-to-pin wiring tables
│   │   ├── motor_controller_circuit.png (.svg)
│   │   ├── esp32_camera_circuit.png (.svg)
│   │   ├── complete_hardware_wiring.png (.svg)
│   │   ├── system_communication_architecture.png (.svg)
│   │   └── tools/                        # generate_diagrams.py, render_png.py
│   └── circuit_diagram/                  # Earlier dark-theme diagrams (superseded)
├── documentation/
│   ├── project_overview.md
│   ├── system_architecture.md
│   ├── working_principle.md
│   ├── hardware_setup.md
│   ├── software_setup.md
│   ├── camera_setup.md
│   ├── motor_control.md
│   ├── troubleshooting.md
│   ├── testing.md
│   └── github_publishing.md
└── assets/
    ├── dashboard_screenshots/
    │   ├── rc_drive_live_stream.png      # Real RC DRIVE capture (50.0.0.40:81/stream)
    │   └── esp32cam_direct_stream.png    # Direct Chrome capture (50.0.0.40:81/stream)
    └── presentation/
        └── Agri_Safety_Robot.pptx
```

---

## 11. Installation Requirements

- **Arduino IDE 2.x** (or 1.8.19+)
- **Espressif ESP32 Board Package** (`esp32 by Espressif Systems`, v3.x recommended because `ledcAttach(pin, freq, res)` is used in the motor firmware)
- **Python 3** (optional, only for serving `dashboard/` locally via `http.server`)
- **Modern web browser** (Chrome, Edge, Firefox)
- **Android Bluetooth Serial Controller app** (for driving `RC_CAR`)

---

## 12. Arduino IDE Setup

1. Open **Arduino IDE → File → Preferences**.
2. Add the official ESP32 Board Manager URL to *Additional Boards Manager URLs*:
   ```text
   https://espressif.github.io/arduino-esp32/package_esp32_index.json
   ```
3. Open **Tools → Board → Boards Manager**, search for **esp32**, and install **esp32 by Espressif Systems**.

Detailed guide: [`documentation/software_setup.md`](documentation/software_setup.md).

---

## 13. Upload — ESP32-WROOM Motor Controller

1. Open `firmware/esp32_motor_controller/motor_controller.ino`.
2. Select **Board:** `ESP32 Dev Module`.
3. Select the correct **COM Port** and click **Upload**.
4. Open **Serial Monitor** at `115200` baud — expected output:
   ```text
   RC CAR READY
   Bluetooth: RC_CAR
   ```

---

## 14. Upload — AI Thinker ESP32-CAM

1. Open `firmware/esp32_camera/esp32_camera.ino`.
2. Replace the placeholder Wi-Fi credentials with your own local hotspot/router credentials (**do not commit real passwords**):
   ```cpp
   const char* ssid = "YOUR_WIFI_SSID";
   const char* password = "YOUR_WIFI_PASSWORD";
   ```
3. Select **Board:** `AI Thinker ESP32-CAM`.
4. Confirm **PSRAM:** Enabled (if option appears) and Partition Scheme: `Huge APP (3MB No OTA/1MB SPIFFS)`.
5. Connect via the USB programmer board (`ESP32-CAM-MB`), select its **COM Port**, and click **Upload**.
6. Open **Serial Monitor** at `115200` baud — expected messages:
   ```text
   PSRAM detected!
   Camera initialized successfully!
   Wi-Fi connected!
   Web server started on port 80
   Stream server started on port 81
   CAMERA IS READY
   Camera Page: http://<ESP32_IP>
   Live Stream: http://<ESP32_IP>:81/stream
   ```

---

## 15. Camera Dashboard Access

### Option A — Built-in ESP32-CAM Webpage (Port 80)
Open the IP printed in Serial Monitor (example from testing: `50.0.0.40`):
- **Dashboard:** `http://50.0.0.40`
- **Direct MJPEG Stream:** `http://50.0.0.40:81/stream`

### Option B — RC DRIVE Local Dashboard (`dashboard/`)
```bash
cd dashboard
python -m http.server 8080
```
Open `http://localhost:8080`. If the camera IP changes after reconnecting to Wi-Fi/hotspot, update it using the inline **Camera IP** bar and click **Apply IP**.

| Real Direct Browser Stream (`50.0.0.40:81/stream`) |
|---|
| ![Direct ESP32-CAM Stream](assets/dashboard_screenshots/esp32cam_direct_stream.png) |

---

## 16. Bluetooth Control Instructions

1. Pair your phone with **`RC_CAR`**.
2. Open a Bluetooth Serial RC controller app and map buttons to these exact characters:

| Key | Movement | Key | Movement |
|---|---|---|---|
| `F` | Forward | `I` | Forward + Right |
| `B` | Backward | `G` | Forward + Left |
| `L` | Steer Left | `H` | Backward + Left |
| `R` | Steer Right | `J` | Backward + Right |
| `S` | Stop All | `1` / `3` / `9` | Drive Speed `100` / `180` / `255` |

Full details: [`documentation/motor_control.md`](documentation/motor_control.md).

---

## 17. Working Principle

1. The operator pairs with the **ESP32-WROOM** over Bluetooth (`RC_CAR`) and sends single-character movement or speed commands.
2. `motor_controller.ino` sets L298N direction pins (`IN1`–`IN4`) and 1000 Hz 8-bit PWM duty cycles (`ENA`, `ENB`) to move or steer the robot.
3. Independently, the **AI Thinker ESP32-CAM** captures QQVGA (`160 × 120`) JPEG frames from the **OV2640** sensor into PSRAM (`fb_count = 2`, `CAMERA_GRAB_LATEST`).
4. The HTTP server on **port `80`** serves the monitoring page, while the streaming server on **port `81`** pushes continuous JPEG frames as `multipart/x-mixed-replace` at `/stream`.
5. The operator inspects the live video feed in a browser to look for wildlife or hidden field hazards before entering.

---

## 18. Troubleshooting

- **Camera feed offline / timeout in dashboard:** Close any duplicate browser tab viewing `:81/stream` (the ESP32-CAM stream handler serves one active client at a time) and verify the device IP in Serial Monitor.
- **Dashboard served over HTTPS:** Browsers block `http://<ESP32_IP>:81/stream` as mixed content. Open the dashboard over **HTTP**.
- **IP address changed:** DHCP assigns new IPs after hotspot/router reconnects. Check Serial Monitor and update the IP in RC DRIVE's inline **Camera IP** bar.
- **Motor does not change speed:** Ensure the `ENA` and `ENB` jumpers on the L298N are removed so PWM reaches the driver.

Full guide: [`documentation/troubleshooting.md`](documentation/troubleshooting.md).

---

## 19. Unverified Items Pending Hardware Check

- **Buck converter powering ESP32-CAM** (`OUT+ 5 V` / `OUT- GND` → ESP32-CAM `5V` / `GND`) — **UNVERIFIED / TO BE TESTED**.
- Exact battery chemistry, voltage, and capacity (`mAh`).
- Exact DC motor count, voltage rating, and stall current.
- Exact buck converter module model and current rating.
- Field power source for ESP32-WROOM (USB vs regulated `5 V`).
- L298N `5V` regulator jumper position and full field-load driving test.
- Whether the motor battery also feeds the buck converter (decides whether the two subsystem grounds are common).
- Drive-motor count / parallel wiring and motor lead polarity.

> **Firmware note:** the Bluetooth sketch (`motor_controller.ino`) has no command-timeout stop — if the Bluetooth link drops mid-move, the last command stays active. The alternate Wi-Fi sketch has a `700 ms` safety stop.

---

## 20. Future Improvements

*(Not yet implemented)*
- Verified battery + buck converter field power integration.
- Unified Wi-Fi control (migrating motor control to the HTTP sketch and pairing it with RC DRIVE).
- AI-based wildlife/animal detection and alerts.
- Ultrasonic/LiDAR obstacle avoidance.
- GPS location tracking and environmental sensors (soil moisture, temperature).
- Higher-resolution / adaptive video streaming.

---

## 21. Contributors & License

- **Project Context:** University Robotics & IoT Project — Agricultural Safety & Smart Field Scout Robot (`AGRI-BOT`)
- **Supervisor:** Sir Bilal Ahmad
- **Contributors:** *Add team member names & GitHub handles here before publishing.*
- **License:** [MIT License](LICENSE) *(chosen as a permissive default — change before publishing if your team/university prefers another license).*
