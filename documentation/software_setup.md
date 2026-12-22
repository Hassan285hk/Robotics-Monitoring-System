# Software Setup Guide

## Prerequisites

- **Arduino IDE** `2.x` (recommended) or `1.8.19+`
- **Espressif ESP32 Board Core (`v3.x`)**
  - Both motor sketches use `ledcAttach(pin, freq, resolution)`, which is part of the **ESP32 Arduino core v3.x** API.
- **Python 3** (optional — only needed to host the `dashboard/` web app locally)
- **Web Browser** (Chrome, Edge, or Firefox)

## 1. Install ESP32 Board Support in Arduino IDE

1. Open **Arduino IDE → File → Preferences**.
2. In **Additional Boards Manager URLs**, add:
   ```text
   https://espressif.github.io/arduino-esp32/package_esp32_index.json
   ```
3. Go to **Tools → Board → Boards Manager**.
4. Search for `esp32` and install **esp32 by Espressif Systems** (`v3.x`).

## 2. Libraries Used (All Bundled with ESP32 Core)

No third-party Library Manager installs are required:
- `Arduino.h`
- `BluetoothSerial.h` (`motor_controller.ino`)
- `esp_camera.h` (`esp32_camera.ino`)
- `WiFi.h` (`esp32_camera.ino`, `wifi_motor_controller.ino`)
- `esp_http_server.h` (`esp32_camera.ino`)
- `WebServer.h` (`wifi_motor_controller.ino`)

## 3. Arduino IDE Settings Reference

| Setting | Motor Controller (`ESP32-WROOM`) | Camera (`AI Thinker ESP32-CAM`) |
|---|---|---|
| **Sketch** | `firmware/esp32_motor_controller/motor_controller.ino` | `firmware/esp32_camera/esp32_camera.ino` |
| **Board** | `ESP32 Dev Module` | `AI Thinker ESP32-CAM` |
| **Partition Scheme** | Default | `Huge APP (3MB No OTA/1MB SPIFFS)` |
| **PSRAM** | N/A | Enabled (if shown) |
| **Upload Speed** | `921600` (or `115200` if flaky) | `115200` (recommended for stability) |
| **Serial Monitor Baud** | `115200` | `115200` |

## 4. Running the Local RC DRIVE Dashboard (Optional)

```bash
cd dashboard
python -m http.server 8080
```

Visit **`http://localhost:8080`** over **HTTP** (do not open `index.html` via `file://` because ES modules require HTTP, and do not use `https://` because browsers block insecure `http://<ESP32_IP>:81/stream` video as mixed content).
