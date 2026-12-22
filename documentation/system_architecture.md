# System Architecture

![Figure 4 — System Communication Architecture](../hardware/diagrams/system_communication_architecture.png)

Editable: [`system_communication_architecture.svg`](../hardware/diagrams/system_communication_architecture.svg) · All diagrams: [`hardware/diagrams/README.md`](../hardware/diagrams/README.md)

> **Note:** the browser dashboard's drive pad (`dashboard/js/hardware.js`) sends HTTP requests only — it is not connected to the Bluetooth firmware. It pairs only with the alternate Wi-Fi sketch below.

## Dual Independent Communication Paths

The system intentionally separates **real-time motor control** and **video streaming** onto two distinct ESP32 boards and two different wireless protocols:

### Path 1 — Motor Control (Bluetooth Classic)

```text
Bluetooth Controller (Phone / Serial RC App)
        │  Bluetooth SPP ("RC_CAR")
        ▼
ESP32-WROOM (motor_controller.ino)
        │  6× GPIO Signals (ENA, IN1, IN2, IN3, IN4, ENB)
        ▼
L298N Dual H-Bridge Motor Driver
        │  OUT1/OUT2 (Ch A) + OUT3/OUT4 (Ch B)
        ▼
DC Motors (Steering Motor + Drive Motors)
```

- **Why separate?** Video streaming consumes significant Wi-Fi bandwidth and CPU time. Keeping motor commands on a dedicated ESP32-WROOM over Bluetooth Classic prevents camera traffic from stalling motor responsiveness.
- **No wired MCU link:** The ESP32-WROOM and ESP32-CAM share no GPIO, UART, or SPI connections.

### Path 2 — Wireless Video Monitoring (Wi-Fi)

```text
OV2640 Camera Sensor
        │  Internal DVP Ribbon Interface
        ▼
AI Thinker ESP32-CAM (esp32_camera.ino)
        │  Wi-Fi STA Mode (HTTP Servers: Port 80 & Port 81)
        ▼
Live MJPEG Stream (http://<ESP32_IP>:81/stream)
        │  HTTP multipart/x-mixed-replace
        ▼
Browser Monitoring Dashboard
  ├── On-device UI: http://<ESP32_IP>/ (Port 80)
  └── Local RC DRIVE Dashboard: http://localhost:8080 (dashboard/)
```

### Alternate HTTP Motor Architecture (Experimental / Not Primary)

An alternate sketch is preserved at [`firmware/esp32_motor_controller_wifi_alt/wifi_motor_controller.ino`](../firmware/esp32_motor_controller_wifi_alt/wifi_motor_controller.ino) that exposes `GET /cmd?c=...` and `GET /speed?v=...` over Wi-Fi with a `700 ms` safety stop timeout. It is designed to pair with the **RC DRIVE** dashboard if the team later migrates away from Bluetooth.
